# CBC Area Bridge (optional BepInEx plugin)

A small BepInEx 6 plugin, independent of the PopTracker pack.
It publishes the active scene as UAT variable `area` and the last loaded room as `room` on ws://localhost:65399.
The pack's scripts/autotracking/area_tabs.lua uses them to switch tabs.
Scene changes are also written to `BepInEx/LogOutput.log`, mainly for debugging purposes. 

## Install
Requires BepInEx 6. Copy `CbcAreaBridge.dll` to `installation folder/BepInEx/plugins/`.
Config is created in the first start at BepInEx/config/cbc.areabridge.cfg, Default port is 65399.

## Build (.NET 6+ SDK)
```
dotnet build -c Release -p:GameDir="/path/to/game folder that contains BepInEx"
```
`GameDir` is the folder with BepInEx; the project compiles against the DLLs BepInEx generated in BepInEx/core and BepInEx/interop.
The output goes bin/Release/net6.0/CbcAreaBridge.dll.

## Test without the game
python3 uat_fake_server.py serves the same UAT variable; typing an area name switched PopTracker tabs.
Area names can be found in the poptracker pack files inside pack/scripts/area_tabs.lua
