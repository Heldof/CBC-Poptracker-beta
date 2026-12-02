// Small UAT websocket server. Protocol: https://github.com/black-sliver/UAT
using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Threading;

namespace CbcAreaBridge
{
    public sealed class UatServer
    {
        private const string WsGuid = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
        private readonly int[] _ports;
        private readonly string _name, _version;
        private readonly Action<string> _log;
        private readonly object _lock = new object();
        private readonly List<Client> _clients = new List<Client>();
        private readonly Dictionary<string, object> _vars = new Dictionary<string, object>();
        private TcpListener _listener;

        public UatServer(int[] ports, string name, string version, Action<string> log)
        {
            _ports = ports; _name = name; _version = version; _log = log;
        }

        public void Start()
        {
            foreach (var port in _ports)
            {
                try
                {
                    // loopback only
                    _listener = new TcpListener(IPAddress.Loopback, port);
                    _listener.Start();
                    _log("UAT server listening on ws://localhost:" + port);
                    break;
                }
                catch (Exception e) { _log("port " + port + " not available: " + e.Message); _listener = null; }
            }
            if (_listener == null) { _log("no port available, UAT server disabled"); return; }
            var t = new Thread(AcceptLoop) { IsBackground = true, Name = "CbcAreaBridge-accept" };
            t.Start();
        }

        // Sets a variable and notifies clients if it changed
        public void SetVar(string name, object value)
        {
            Client[] targets;
            lock (_lock)
            {
                if (_vars.TryGetValue(name, out var old) && Equals(old, value)) return;
                _vars[name] = value;
                targets = _clients.ToArray();
            }
            var msg = Pack(new[] { VarObj(name, value) });
            foreach (var c in targets) c.Send(msg);
        }

        private static Dictionary<string, object> VarObj(string name, object value)
            => new Dictionary<string, object> { ["cmd"] = "Var", ["name"] = name, ["value"] = value };

        private static string Pack(IEnumerable<Dictionary<string, object>> cmds) => JsonSerializer.Serialize(cmds);

        private void AcceptLoop()
        {
            while (true)
            {
                TcpClient tcp;
                try { tcp = _listener.AcceptTcpClient(); } catch { return; }
                var t = new Thread(() => ClientLoop(tcp)) { IsBackground = true, Name = "CbcAreaBridge-client" };
                t.Start();
            }
        }

        private void ClientLoop(TcpClient tcp)
        {
            Client c = null;
            try
            {
                tcp.NoDelay = true;
                var stream = tcp.GetStream();
                if (!Handshake(stream)) { tcp.Close(); return; }
                c = new Client(tcp, stream);
                lock (_lock) _clients.Add(c);
                _log("client connected");
                c.Send(Pack(new[] { new Dictionary<string, object> {
                    ["cmd"] = "Info", ["protocol"] = 0, ["name"] = _name, ["version"] = _version,
                    ["features"] = new string[0], ["slots"] = new string[0] } }));
                string text;
                while ((text = c.ReadMessage()) != null) Handle(c, text);
            }
            catch (Exception e) { _log("client error: " + e.Message); }
            finally
            {
                if (c != null) lock (_lock) _clients.Remove(c);
                try { tcp.Close(); } catch { }
                _log("client disconnected");
            }
        }

        private static bool Handshake(NetworkStream s)
        {
            var sb = new StringBuilder();
            var buf = new byte[1];
            while (sb.Length < 8192)
            {
                if (s.Read(buf, 0, 1) <= 0) return false;
                sb.Append((char)buf[0]);
                if (sb.Length >= 4 && sb.ToString(sb.Length - 4, 4) == "\r\n\r\n") break;
            }
            string key = null;
            foreach (var line in sb.ToString().Split(new[] { "\r\n" }, StringSplitOptions.RemoveEmptyEntries))
            {
                int i = line.IndexOf(':');
                if (i > 0 && line.Substring(0, i).Trim().Equals("Sec-WebSocket-Key", StringComparison.OrdinalIgnoreCase))
                    key = line.Substring(i + 1).Trim();
            }
            if (key == null) return false;
            string accept = Convert.ToBase64String(SHA1.Create().ComputeHash(Encoding.ASCII.GetBytes(key + WsGuid)));
            var resp = "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + accept + "\r\n\r\n";
            var bytes = Encoding.ASCII.GetBytes(resp);
            s.Write(bytes, 0, bytes.Length);
            return true;
        }

        private void Handle(Client c, string text)
        {
            JsonDocument doc;
            try { doc = JsonDocument.Parse(text); }
            catch { throw new InvalidDataException("not valid json"); }
            using (doc)
            {
                if (doc.RootElement.ValueKind != JsonValueKind.Array) throw new InvalidDataException("not an array");
                var replies = new List<Dictionary<string, object>>();
                foreach (var cmd in doc.RootElement.EnumerateArray())
                {
                    string name = cmd.ValueKind == JsonValueKind.Object && cmd.TryGetProperty("cmd", out var cn) && cn.ValueKind == JsonValueKind.String ? cn.GetString() : null;
                    if (name == "Sync")
                    {
                        if (cmd.TryGetProperty("slot", out var slot) && slot.ValueKind == JsonValueKind.String && slot.GetString() != "")
                        {
                            replies.Add(new Dictionary<string, object> { ["cmd"] = "ErrorReply", ["name"] = "Sync", ["argument"] = "slot", ["reason"] = "bad value" });
                            continue;
                        }
                        lock (_lock) foreach (var kv in _vars) replies.Add(VarObj(kv.Key, kv.Value));
                    }
                    else
                    {
                        replies.Add(new Dictionary<string, object> { ["cmd"] = "ErrorReply", ["name"] = name ?? "", ["reason"] = name == null ? "missing argument" : "unknown cmd" });
                    }
                }
                if (replies.Count > 0) c.Send(Pack(replies));
            }
        }

        private sealed class Client
        {
            private readonly TcpClient _tcp; private readonly NetworkStream _s; private readonly object _wlock = new object();
            public Client(TcpClient tcp, NetworkStream s) { _tcp = tcp; _s = s; }

            public void Send(string text)
            {
                try { WriteFrame(0x1, Encoding.UTF8.GetBytes(text)); } catch { try { _tcp.Close(); } catch { } }
            }

            private void WriteFrame(int opcode, byte[] payload)
            {
                lock (_wlock)
                {
                    var ms = new MemoryStream();
                    ms.WriteByte((byte)(0x80 | opcode));
                    if (payload.Length < 126) ms.WriteByte((byte)payload.Length);
                    else if (payload.Length <= 0xFFFF) { ms.WriteByte(126); ms.WriteByte((byte)(payload.Length >> 8)); ms.WriteByte((byte)payload.Length); }
                    else { ms.WriteByte(127); for (int i = 7; i >= 0; i--) ms.WriteByte((byte)((long)payload.Length >> (8 * i))); }
                    ms.Write(payload, 0, payload.Length);
                    var b = ms.ToArray();
                    _s.Write(b, 0, b.Length);
                }
            }

            private void ReadExact(byte[] buf, int n)
            {
                int got = 0;
                while (got < n) { int r = _s.Read(buf, got, n - got); if (r <= 0) throw new EndOfStreamException(); got += r; }
            }

            public string ReadMessage()
            {
                var data = new MemoryStream(); int firstOp = 0;
                while (true)
                {
                    var h = new byte[2]; ReadExact(h, 2);
                    bool fin = (h[0] & 0x80) != 0; int op = h[0] & 0x0F; bool masked = (h[1] & 0x80) != 0; long len = h[1] & 0x7F;
                    if (len == 126) { var e = new byte[2]; ReadExact(e, 2); len = (e[0] << 8) | e[1]; }
                    else if (len == 127) { var e = new byte[8]; ReadExact(e, 8); len = 0; for (int i = 0; i < 8; i++) len = (len << 8) | e[i]; }
                    if (len > 1 << 20) throw new InvalidDataException("frame too large");
                    var mask = new byte[4]; if (masked) ReadExact(mask, 4);
                    var p = new byte[len]; if (len > 0) ReadExact(p, (int)len);
                    if (masked) for (int i = 0; i < p.Length; i++) p[i] ^= mask[i % 4];
                    if (op == 0x8) { try { WriteFrame(0x8, new byte[0]); } catch { } return null; }
                    if (op == 0x9) { WriteFrame(0xA, p); continue; }
                    if (op == 0xA) continue;
                    if (op != 0) firstOp = op;
                    data.Write(p, 0, p.Length);
                    if (fin) { if (firstOp == 0x1) return Encoding.UTF8.GetString(data.ToArray()); data = new MemoryStream(); firstOp = 0; }
                }
            }
        }
    }
}
