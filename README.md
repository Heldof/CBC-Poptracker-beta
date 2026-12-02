<h1 align="center">CBC PopTracker (beta)</h1>

<p align="center">
  A PopTracker pack for Castlevania: Belmont's Curse running with the Archipelago randomizer,
  plus an optional plugin that switches tabs automatically.
</p>

---

> This project is meant to be a temporal solution until a better implementation is made in the main AP project.
> It is an early beta, even tho I did a lot of testing and review, I wouldn't be surprised if there are bugs or wrong logic.
> 


## Contents

- [Requirements](#requirements)
- [Installing the pack](#installing-the-pack)
- [Installing the plugin (optional)](#installing-the-plugin-optional)
- [Building the plugin yourself](#building-the-plugin-yourself)
- [More Info](#more-info)
- [Credits](#credits)
- [License](#license)

## Requirements


**Poptracker** [PopTracker](https://github.com/black-sliver/PopTracker) **0.18 or newer** 
In case you use the autotab plugin, you'll need **BepInEx 6**. You should have it already because the APworld needs it.

## Installing the pack

1. Grab the latest poptracker zip from [latest release](https://github.com/Heldof/CBC-Poptracker-beta/releases/latest).
2. You can drag the .zip file to Poptracker window to install it or copy it to the poptracker folder.
3. Open **Castlevania: Belmont's Curse** tab.
4. Click the grey AP button. A new window will open.
5. Write the server's host followed by : and then the port (5 digit number), then click OK.
6. Enter the slot name, the one in the yaml file.
7. If the server has password, enter it, else, press OK with the field empty.

If done correctly, AP text will turn green, meaning it is connected and autotracking.

## Installing the plugin (optional)

The plugin makes the tracker change tab automatically when you change areas.

1. Get `CbcAreaBridge.dll` from the [latest release](https://github.com/Heldof/CBC-Poptracker-beta/releases/latest).
2. Drop it in the installation folder: installation folder/BepInEx/plugins 
3. PopTracker talks to the plugin through UAT on `ws://localhost:65399`.
   If it doesn't connect on its own, use PopTracker's UAT button to connect. (The one next to AP connect button, should be green if connected)
4. Tracker should change tab when you change area now.

The plugin uses a localhost server, so naturally can be used for offline/lan servers.

## Building the plugin yourself

You'll need the **.NET 6 SDK** or newer.

```bash
cd plugin
dotnet build -c Release -p:GameDir="/path/to/the/game/folder"
```

`GameDir` is the folder that contains `BepInEx`. The result is `plugin/bin/Release/net6.0/CbcAreaBridge.dll`.

## More Info

This pack is developing along the APworld while it is getting features and it's building the logic. It follows the APworld so expect apworld issues to be present here too. I will not fix anything that the apworld doesn't, this is more a tool for development rather than a project made to last.

## Credits

- **[Odyce](https://github.com/Odyce/Belmont_s_Curse_APWorld)**, creator of the Archipelago world for the game.
- **[black-sliver](https://github.com/black-sliver/UAT)**, creator of the UAT protocol.
- **[Gamer Guides](https://www.gamerguides.com/)** Backgrounds, a lot of help with the first wave of check placements.

## License

This code is published under MIT license, see [`LICENSE`](LICENSE) for more info. Castlevania and its art are a Konami trademark.
