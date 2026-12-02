// Sends the active scene ("area") and the last loaded room ("room") to PopTracker over UAT.
using System;
using BepInEx;
using BepInEx.Configuration;
using BepInEx.Unity.IL2CPP;
using UnityEngine.Events;
using UnityEngine.SceneManagement;

namespace CbcAreaBridge
{
    [BepInPlugin("cbc.areabridge", "CBC Area Bridge", "0.3.0")]
    public class Plugin : BasePlugin
    {
        private static Plugin _self;
        private UatServer _server;
        private ConfigEntry<int> _port;

        public override void Load()
        {
            _self = this;
            _port = Config.Bind("Server", "Port", 65399, "UAT websocket port (PopTracker default is 65399, fallback 44444).");
            _server = new UatServer(new[] { _port.Value, 44444 }, "CBC Area Bridge", "0.3.0", s => Log.LogInfo(s));
            _server.Start();
            SceneManager.activeSceneChanged += (UnityAction<Scene, Scene>)OnActiveSceneChanged;
            SceneManager.sceneLoaded += (UnityAction<Scene, LoadSceneMode>)OnSceneLoaded;
            Publish("load");
            Log.LogInfo("CBC Area Bridge ready");
        }

        private static void OnActiveSceneChanged(Scene from, Scene to) => _self.Publish("active-changed " + from.name + " -> " + to.name);

        private static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            var n = scene.name;
            if (!string.IsNullOrEmpty(n) && (n.Contains("Room") || n.Contains("Boss") || n.Contains("_MVP_")))
                _self._server?.SetVar("room", n);
            _self.Publish("loaded " + n + " (" + mode + ")");
        }

        private void Publish(string why)
        {
            try
            {
                var name = SceneManager.GetActiveScene().name ?? "";
                Log.LogInfo("scene event: " + why + " | active scene = '" + name + "'");
                _server?.SetVar("area", name);
            }
            catch (Exception e) { Log.LogWarning("publish failed: " + e.Message); }
        }
    }
}
