# WristLab Core

Run python sync.py with Pillow installed to regenerate the eight sibling Garmin repositories from App.mc and template. This replaces generated files including their README and scripts. Edit the template here first. Each generated repository is independently buildable. Run python build.py with a private RSA 4096-bit development PKCS#8 dev.der in this directory to produce both device ZIPs in each build directory. Never share the key.

These are development previews. Use synthetic credentials and isolated test systems until the Garmin simulator and physical device paths have been tested.

