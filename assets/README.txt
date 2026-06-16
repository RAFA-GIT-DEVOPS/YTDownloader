Drop these files here BEFORE building. The build scripts pick them up
automatically and quietly skip any that are absent.

1. deno.exe     -> REQUIRED for YouTube. yt-dlp uses the Deno JavaScript
                   runtime to solve YouTube's signature/"n" challenges.
                   Without it you get limited formats and HTTP 403 errors.
                   Download from https://github.com/denoland/deno/releases
                   (deno-x86_64-pc-windows-msvc.zip), unzip, copy deno.exe here.

2. ffmpeg.exe   -> bundled into the app so video+audio merging and MP3
                   conversion work out of the box. Download a static build
                   from https://www.gyan.dev/ffmpeg/builds/ (the "essentials"
                   build), unzip, and copy ffmpeg.exe here.

3. icon.ico     -> the app + installer icon. Any 256x256 .ico works.

Note: the first download (or first run) also fetches the small EJS challenge
solver script from GitHub; it is then cached. So the first YouTube download
needs an internet connection (it always does anyway).
