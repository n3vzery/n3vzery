# n3vzery

I write Rust and C++, mostly mods and forks of software I use every day: messengers, a file manager, an Android home screen. The rest is speedrun tooling and tools that let AI agents operate a real computer.

Most of it runs on Windows. Some of it runs on Linux. All of it started as something I needed myself.

[Codeberg](https://codeberg.org/nevzery) · [GitLab](https://gitlab.com/n3vzery) · [speedrun.com](https://www.speedrun.com/users/nevzery) · Discord: `n3vzery`

## AI and developer tools

| Project | Description | Language |
| :--- | :--- | :---: |
| [**muse-pc-use**](https://github.com/n3vzery/muse-pc-use) | Lets Muse operate a Windows PC: files, shell commands, live terminals, screenshots, mouse and keyboard. Four permission modes, from read-only Observe to Turbo. | `Rust` |
| [**rust-porting-skills**](https://github.com/n3vzery/rust-porting-skills) | Agent Skills for porting code to Rust: migration steps, FFI safety, floating-point compatibility, benchmarking. | `Markdown` |
| [**sav-editor**](https://github.com/n3vzery/sav-editor) | VS Code and rscode extension that opens game `.sav` files as editable JSON. Rust core compiled to WebAssembly. | `Rust / WASM` |

## Messaging

| Project | Description | Language |
| :--- | :--- | :---: |
| [**SelfMax**](https://github.com/n3vzery/SelfMax) | MAX messenger mod with trackers removed and per-chat end-to-end encryption through `/smx` commands. | `Smali` |
| [**kilogram**](https://github.com/n3vzery/kilogram) | Telegram Desktop fork with a built-in WebSocket proxy for networks where Telegram is blocked, plus interface tweaks. | `C++` |
| [**tg-ws-proxy-linux-wayland**](https://github.com/n3vzery/tg-ws-proxy-linux-wayland) | Local MTProto proxy for Telegram Desktop on Linux. GTK4 interface, works under Wayland. | `Python` |
| [**telegram-password-generator**](https://github.com/n3vzery/telegram-password-generator) | Telegram Mini App that generates passwords on the device. Nothing leaves the phone. | `JavaScript` |

## Desktop, Android and speedrunning

| Project | Description | Language |
| :--- | :--- | :---: |
| [**rusty-launcher**](https://github.com/n3vzery/rusty-launcher) | Android home screen launcher. Rust core, native Views shell, Kotlin only where Android requires it. | `Rust / Kotlin` |
| [**nztool_oar**](https://github.com/n3vzery/nztool_oar) | Speedrun tool for One-Armed Robber: macros, configurable hotkeys, themes, automatic updates. Official tool of the mod team. | `Rust` |
| [**BoneroomsSpeedrunMod**](https://github.com/n3vzery/BoneroomsSpeedrunMod) | Potato Mode for The Bonerooms. Drops graphics settings for higher FPS in runs. Allowed on the leaderboard. | `C#` |

## Upstream contributions

I also send fixes upstream instead of keeping them in forks:

- [RustyFiles](https://github.com/gelenmedya/rustyfiles): update channels (Stable, Canary, Nightly), desktop snow, selection behavior, Dock fixes.
- [rscode](https://github.com/rokartur/rscode): editor associations, terminal and viewport fixes.
- [ShareX-Canary](https://github.com/ShareX/ShareX-Canary): upload error reporting and destination handling.
- [ObsLite](https://github.com/25Dark25/ObsLite): recording and interface fixes.

## Latest releases

[![muse-pc-use](https://img.shields.io/github/v/release/n3vzery/muse-pc-use?style=flat-square&label=muse-pc-use&color=3b8ed0&labelColor=1a1a2e)](https://github.com/n3vzery/muse-pc-use/releases/latest)
[![SelfMax](https://img.shields.io/github/v/release/n3vzery/SelfMax?style=flat-square&label=SelfMax&color=3b8ed0&labelColor=1a1a2e)](https://github.com/n3vzery/SelfMax/releases/latest)
[![kilogram](https://img.shields.io/github/v/release/n3vzery/kilogram?style=flat-square&label=kilogram&color=3b8ed0&labelColor=1a1a2e)](https://github.com/n3vzery/kilogram/releases/latest)
[![nztool_oar](https://img.shields.io/github/v/release/n3vzery/nztool_oar?style=flat-square&label=nztool_oar&color=3b8ed0&labelColor=1a1a2e)](https://github.com/n3vzery/nztool_oar/releases/latest)
[![rusty-launcher](https://img.shields.io/github/v/release/n3vzery/rusty-launcher?style=flat-square&label=rusty-launcher&color=3b8ed0&labelColor=1a1a2e)](https://github.com/n3vzery/rusty-launcher/releases/latest)

## Support

If one of these projects saves you time, you can send a donation. No pressure, the code stays free either way.

<details>
<summary>Cryptocurrency addresses</summary>

| Currency | Address |
| :--- | :--- |
| Solana | `E61oCnHN6LX6C8sperR9qwTnfV4LNVAikeUDgduo5fTz` |
| Ethereum | `0xE842619E0AfF13F6440d6a2813a36273265fd7C8` |
| Bitcoin | `bc1qajqs67eut9zjm2s07rpxkp0xqynchmhuu4vprs` |
| TON (GRAM) | `UQBj3WVzC-SpWNS1vVeEk8HTo9m_ZpgQ0aVdHB5CQLRtjYLr` |
| USDT (TRC20) | `TBDtLigEyPxVyRsbPvbS3Wpq33ZQ3ErrcQ` |

</details>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/n3vzery/n3vzery/main/output/github-contribution-grid-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/n3vzery/n3vzery/main/output/github-contribution-grid-snake.svg" />
  <img alt="Contribution graph snake" src="https://raw.githubusercontent.com/n3vzery/n3vzery/main/output/github-contribution-grid-snake.svg" />
</picture>
