from pathlib import Path
from PIL import Image,ImageDraw
import uuid,subprocess,os
os.chdir(Path(__file__).parent)
src=Path('template')
apps=['proxmox Proxmox FF8A30','uptime-kuma Kuma 51D88A','prometheus Prometheus FF6253','home-assistant Home 44B9F0','unifi UniFi 568CFF','pbs Backup AE85FF','ollama Ollama D6DCE5','adsb ADSB FFD05A']
for idx,spec in enumerate(apps):
 slug,label,color=spec.split()
 name='WL'+label
 p=Path('../garmin-'+slug)
 def write(f,s):
  out=p/f
  out.parent.mkdir(exist_ok=True,parents=True)
  out.write_text(s,encoding='utf8')
 for f in src.rglob('*'):
  if f.is_file() and '__pycache__' not in f.parts:
   s=f.read_text(encoding="utf-8").replace('TwoFAuth',name).replace('2FAuth','WristLab '+label)
   if f.name=='manifest.xml':
    s=s.replace('656d81a845da4584b96f665316224ae8',uuid.uuid5(uuid.NAMESPACE_URL,'wristlab/'+slug).hex).replace(name+'App','LabApp')
   if f.suffix=='.java':
    s=s.replace('return Serializer.serialize(properties);','''Console c = System.console();
        if(c != null) {
            int m = Integer.parseInt(c.readLine("Refresh minutes (0,5,15,30,60): "));
            if(!java.util.Set.of(0,5,15,30,60).contains(m)) throw new IllegalArgumentException("Invalid interval");
            properties.put("minutes", m);
            if(properties.containsKey("manage")) properties.put("manage","yes".equalsIgnoreCase(c.readLine("Enable controls (yes/no): ")));
            if(properties.containsKey("online")) properties.put("online","yes".equalsIgnoreCase(c.readLine("Online aircraft lookup (yes/no): ")));
            if(properties.containsKey("hide")) properties.put("hide","yes".equalsIgnoreCase(c.readLine("Hide stopped guests (yes/no): ")));
        }
        return Serializer.serialize(properties);''')
   write(str(f.relative_to(src)).replace('TwoFAuth',name),s)
 write('source/core/App.mc',Path('App.mc').read_text().replace('LABEL',label).replace('SLUG',slug).replace('0xCOLOR','0x'+color))
 props=['baseUrl','token','instanceName','minutes']
 strings=dict(zip(props,['Gateway HTTPS URL (no trailing slash)','Access token','Instance name','Refresh minutes']))
 strings['manage']='Enable controls'
 strings['online']='Look up aircraft type and registration'
 strings['hide']='Hide stopped guests'
 strings['AppName']='WristLab '+label
 for m in [0,5,15,30,60]:strings['M'+str(m)]=str(m) if m else 'Off'
 write('resources/strings/strings.xml','<strings>'+''.join(f'<string id="{k}">{v}</string>' for k,v in strings.items())+'</strings>')
 write('resources/settings/properties.xml','<properties>'+''.join(f'<property id="{k}" type="string"></property>' for k in props[:3])+'<property id="minutes" type="number">15</property><property id="manage" type="boolean">false</property><property id="online" type="boolean">false</property><property id="hide" type="boolean">false</property></properties>')
 write('resources/settings/settings.xml','<settings>'+''.join(f'<setting propertyKey="@Properties.{k}" title="@Strings.{k}"><settingConfig type="{t}"/></setting>' for k,t in zip(props,['alphaNumeric','password','alphaNumeric']))+'<setting propertyKey="@Properties.minutes" title="@Strings.minutes"><settingConfig type="list">'+''.join(f'<listEntry value="{m}">@Strings.M{m}</listEntry>' for m in [0,5,15,30,60])+'</settingConfig></setting><setting propertyKey="@Properties.manage" title="@Strings.manage"><settingConfig type="boolean"/></setting></settings>')
 xml=p/'resources/settings/settings.xml'
 pref={'proxmox':'hide','adsb':'online'}.get(slug)
 if pref:
  xml.write_text(xml.read_text().replace('</settings>',f'<setting propertyKey="@Properties.{pref}" title="@Strings.{pref}"><settingConfig type="boolean"/></setting></settings>'))
 if slug not in ('proxmox','pbs'):
  import re
  xml.write_text(re.sub('<setting propertyKey="@Properties.manage".*?</setting>', '',xml.read_text()))
 im=Image.new('RGB',(256,256),'#080808')
 d=ImageDraw.Draw(im)
 d.arc((15,15,241,241),115,425,'#'+color,14)
 d.ellipse((116,218,140,242),'white')
 path=[[(66,78),(190,78),(190,120),(66,120),(66,174),(190,174),(190,120)],[(43,128),(93,128),(114,70),(143,179),(164,128),(210,128)],[(60,170),(104,110),(140,141),(193,70)],[(54,125),(128,60),(202,125),(183,125),(183,182),(74,182),(74,125),(54,125)],[(62,108),(95,87),(162,87),(194,108)],[(64,91),(192,91),(192,174),(64,174),(64,91),(64,120),(192,120)],[(128,54),(193,166),(63,166),(128,54),(128,128),(193,166),(63,166),(128,128)],[(60,144),(128,99),(128,54),(128,99),(196,144),(128,122),(128,181),(100,191),(155,191)]][idx]
 d.line(path,'#'+color,16,joint='curve')
 if idx==4:
  d.arc((80,119,176,195),210,330,'#'+color,16)
  d.ellipse((116,158,140,182),'white')
 im.save(p/'logo.png')
 im.resize((54,54),Image.Resampling.LANCZOS).save(p/'resources/drawables/launcher.png')
 write('README.md',f'''# WristLab {label}
![Logo](logo.png)

Connect IQ watch app for the Garmin profiles listed in the release notes. Requires WristLab Gateway v2 with a token scoped to `{slug}`.

Run `python scripts/ciq.py sideload --key path/to/key.der` with Connect IQ SDK 9.2 and Java installed. Copy build/{name}.prg to GARMIN/APPS and disconnect. Copy build/{name}-settings.json beside the launcher in scripts/sideload-settings. Run Configure {name}.cmd, then transfer {name}.SET to GARMIN/APPS/SETTINGS. Delete the local SET after transfer. Store builds use Connect IQ settings with the same gateway URL and token.

Swipe up or down to scroll, tap a row to open it, swipe right to go back and tap the list footer to refresh. UP/DOWN, START, BACK and hold UP for refresh, favourites, charts and diagnostics. A timestamp indicates cached readings. Background updates are best effort.
''')
 if (p/'preview.png').is_file():
  with (p/'README.md').open('a') as desc:print('\n![v0.2 simulator preview](preview.png)',file=desc)
 with (p/'README.md').open('a') as desc:desc.write(f'''\n## Releases

Download the Setup ZIP from [Releases](https://github.com/willtheorangeguy/{p.name}/releases/latest). Use COMPATIBILITY.md to select the folder for your watch. Copy only the PRG from that folder, keeping its short filename. A single shared build is placed at the ZIP root. The sample SET uses dummy credentials. Install the program and settings on separate USB connections.

Publishing a GitHub release with a tag matching the manifest (for example v0.2.1) builds all manifest profiles, signs with a temporary development key and attaches the PRGs, sideload kits, example settings, IQ package and SHA-256 checksums. To recover a failed build, dispatch Build Connect IQ release with the same tag. Use a persistent private signing key locally for Store submissions.

Maintainers can refresh the encrypted Actions profile chunks using `python scripts/profiles.py PATH_TO_CONNECTIQ willtheorangeguy/{p.name}` with GitHub CLI authenticated. Supply the directory containing the installed Devices folder from the SDK Manager. The workflow downloads the pinned Linux SDK independently. Keep scripts/devices.json aligned with the manifest. SHA-256 grouping is checked against the actual signed bytes on each build.
''')
 if not (p/'.git').exists():subprocess.run(['git','init','-q',str(p)],check=True)
