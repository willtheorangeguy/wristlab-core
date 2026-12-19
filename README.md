# WristLab Core

Run python sync.py with Pillow installed to regenerate the eight sibling Garmin repositories from App.mc and template. This replaces generated files including their README and scripts. Edit the template here first. Each generated repository is independently buildable. Run python build.py with a private RSA 4096-bit development PKCS#8 dev.der in this directory to build every manifest profile, group identical signed binaries and create build/WristLab-Setup.zip. See COMPATIBILITY.md in each app folder for the watch-to-file mapping. Never share the key.

These are development previews. Use synthetic credentials and isolated test systems until the Garmin simulator and physical device paths have been tested.
