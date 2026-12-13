# YouTube Recap Utility 1.0.0

An unofficial, local-first Windows application for exploring your YouTube viewing history and creating shareable recap cards. Not affiliated with Google or YouTube.

## Download for Windows

[Download YouTube Recap Utility for Windows](https://github.com/Cothilian/youtube-recap-utility/releases) — Windows x64. Once the binary release is available, download the ZIP archive, extract all files and launch `YouTubeRecap.exe`. No Python installation is required.

### Windows SmartScreen

The executable is unsigned and may trigger a Microsoft Defender SmartScreen reputation warning. Download only from this repository and compare the SHA-256 checksum with the published checksum file. Scan the extracted executable with your antivirus. A matching checksum confirms integrity, not safety. If you have verified the download and trust it, More info → Run anyway may be available. Do not disable Windows security features.

## Screenshots

All screenshots use fictional demonstration data.

![Main application window](screenshots/01-main-window.png)

| Your YouTube Recap | Top 5 Channels |
| --- | --- |
| ![Your YouTube Recap](screenshots/02-your-recap.png) | ![Top 5 Channels](screenshots/03-top-channels.png) |

| Monthly Activity | Overview |
| --- | --- |
| ![Monthly Activity](screenshots/04-monthly-activity.png) | ![Overview](screenshots/05-overview.png) |

## Try the demonstration dataset

Download [demo-watch-history-2026.json](demo-watch-history-2026.json), open it in the application and select 2026. It contains 10,000 synthetic viewing events and no personal viewing history. Leave thumbnail downloading disabled for this dataset because its video and channel identifiers are fictional.

## Getting started

Install Python 3.11 or newer from python.org (including Tkinter and the Python launcher). Extract the source archive, double-click Build-Windows.bat, then launch dist/YouTubeRecap.exe. The built executable does not require Python on the destination computer. The source package contains a build script, not a prebuilt Windows executable. For a published Windows binary, check the repository Releases page. Unsigned binaries may trigger Windows SmartScreen; verify the download and checksum before running.

## Export your history

1. Visit https://takeout.google.com/.
2. Deselect all.
3. Select YouTube and YouTube Music.
4. Under All YouTube data included, select only history.
5. Under Multiple formats, choose JSON for history.
6. Select Next step, create export, download and extract the archive.

Open YouTube and YouTube Music/history/watch-history.json (names may be localized).

## Using the application

Choose your time zone before importing (default: Europe/Stockholm). Import the JSON file, choose a year or edit the date range (YYYY-MM-DD), and select channels, videos or months. Views are recorded viewing events, not verified completed videos or watch time. Ads and unconfirmed records are excluded by default. Some records lack channel information. Title limit 0 means unlimited; full names remain in CSV. Hover over shortened titles to see the original.

Recap opens a nine-card slideshow. Use Previous/Next, arrow keys, Space, pagination dots or click either half of the card. Play advances at the chosen interval and stops at the last card. Escape exits fullscreen. Hide cards before exporting; review exported images before sharing. The final Overview summarizes the selected period. Monthly charts show the latest 12 active months. Daily averages use the selected calendar range. Favorite weekday and hour are separate counts.

Six interface languages are available; some controls and diagnostics remain English. Settings and window geometry are retained across versions.

## Privacy and limitations

Statistics are computed locally from your selected JSON file. No account login, API key, analytics or duration lookup is required. Optional Download thumbnails asks for consent before requesting selected video/channel images from YouTube and Google image hosts; those services receive the requested identifiers and ordinary connection information such as IP address. Channel images are best effort; placeholders are used when unavailable. The build script downloads dependencies from Python package repositories. The application stores preferences and downloaded thumbnails in %LOCALAPPDATA%/YouTubeRecap (home directory fallback on other systems). Close the application before deleting that directory to reset preferences and remove cached images. Your original Takeout file is not modified. CSV and PNG exports can reveal private viewing habits; inspect them before sharing. Existing legacy duration databases are not used or removed.

## Development and release status

Install dependencies with `python -m pip install -r requirements.txt`. Run `python recap.py` from the source directory. Run `python -m unittest discover` with a graphical desktop available (or xvfb-run on Linux). The project is licensed under MIT (see LICENSE). The Windows release binary must be built and tested separately. Third-party components retain their own licenses (see THIRD_PARTY.md).
