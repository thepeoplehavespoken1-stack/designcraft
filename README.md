# Studio tools (ready-built)

## effectcraft/effectcraft-cli.xz
EffectCraft command-line tool, built Dec 3 2026 from storytold/effectcraft commit 9dcb887 (version 0.26.0).
Built on Ubuntu 24.04 (needs glibc 2.39 or newer; Debian 12 is too old, Debian 13 / Ubuntu 24.04 work).
sha256 of the .xz: ef2a02b6061e6ca8f9f3aafe817e86bc6368c4948d4a2c7ee95164041c6e89a5

Use:
    xz -d effectcraft-cli.xz && chmod +x effectcraft-cli
    ./effectcraft-cli render effectcraft/title-test.ecproj --comp Title --out title.webm --format webm --channels rgba
    ffmpeg -i video.mp4 -c:v libvpx-vp9 -i title.webm -filter_complex "[0:v][1:v]overlay=0:0:format=auto" out.mp4

Tested Dec 3 2026: renders with no screen and no graphics card (about 2 seconds for a 3 second tall title, plus about 11 seconds to pack it as see-through WebM).
Change the words: ./effectcraft-cli exec layer.setText --params '{"layer":53,"text":"NEW WORDS"}' title-test.ecproj --save

## effectcraft/craft-bundle.tar.xz (the studio's copy)
One folder `craft/`: `effectcraft-cli` (a small starter script), `effectcraft-cli.bin`, `lib/` (the system library it was built against, so it runs on older Linux such as Debian 12), `tpl/` (24 title templates: 6 looks x TPHS/WWW x tall/wide, plus manifest.json), VERSION.
sha256: 78b89846b1cb2aac938eb1fda8ec85ec0cc03f886fda6a64d4047b108aeade3a
The templates are made by effectcraft/src/mk_craft.py.
