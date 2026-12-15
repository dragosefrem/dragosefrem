from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import base64, random, json, urllib.request

def draw(month, day, code):
    random.seed(42)
    art = Path('day.jpg' if day else 'night.jpg')
    data = base64.b64encode(art.read_bytes()).decode()
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1350 450" width="1350" height="450"><title>Timișoara from the windowsill</title><image width="1350" height="450" xlink:href="data:image/jpeg;base64,{data}"/>']
    add = out.append
    winter = month in (12,1,2)
    tint = '#bedfff' if winter else '#ec8020' if month>=9 else '#ffbadc' if month<6 else '#ffe383'
    add(f'<rect width="100%" height="100%" fill="{tint}" opacity="{.11 if winter else .055}"/>')
    if code>=2:
        add(f'<rect width="100%" height="100%" fill="#465065" opacity="{.38 if day else .22}"/>')
    def glow(x,y,color,r):
        add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"><animate attributeName="opacity" values=".3;1;.3" dur="{random.randint(3,6)}s" begin="-{random.randint(0,5)}s" repeatCount="indefinite"/></circle>')
    if not day and code<3:
        for x,y in [(605,51),(648,35),(865,26),(876,68),(1054,46),(1104,105),(1276,40)]:
            glow(x,y,'#fffada',2.4)
    if month==12:
        for i in range(24):
            glow(42+15*i,20+(i%8)*(8-i%8),['#ffdb68','#fff8c6','#ff7050'][i%3],3.7)
    for x,y in [(546,290),(586,294),(823,330),(937,344),(1110,345)]:
        add(f'<rect x="{x}" y="{y}" width="9" height="2" fill="#ffefaa"><animate attributeName="x" values="{x};{x+8};{x}" dur="4s" repeatCount="indefinite"/></rect>')
    snow = code in (71,73,75,77,85,86)
    rain = code>=51 and not snow
    if rain or snow or month in (3,4,10,11):
        color = '#ceeaff' if rain else 'white' if snow else '#ffbf67' if month>6 else '#ffcde4'
        for i in range(95 if rain or snow else 14):
            x=random.randrange(480,1400)
            speed=random.choice([1,1.3,1.5]) if rain else random.randint(7,14)
            add(f'<rect x="{x}" y="-12" width="{1 if rain else 4}" height="{11 if rain else 3}" fill="{color}" opacity=".72"><animateTransform attributeName="transform" type="translate" from="0 0" to="-45 470" begin="-{i*.73:.2f}s" dur="{speed}s" repeatCount="indefinite"/></rect>')
    return ''.join(out)+'</svg>'

if __name__=='__main__':
    now=datetime.now(ZoneInfo('Europe/Bucharest'))
    url='https://api.open-meteo.com/v1/forecast?latitude=45.75&longitude=21.23&current=is_day,weather_code'
    try:
        with urllib.request.urlopen(url,timeout=15) as response:
            current=json.load(response)['current']
        day,code=bool(current['is_day']),int(current['weather_code'])
        print(day,code)
    except (OSError,ValueError,KeyError,TypeError):
        print('Weather unavailable, using local clock')
        day,code=7<=now.hour<18,0
    Path('window.svg').write_text(draw(now.month,day,code))

    # Use the same lighting decision as the panorama.
    matrix = ('0.78 0 0 0 0  0 1.04 0 0 0  0.39 0 0.85 0 0  0 0 0 1 0'
              if day else '1 0 0 0 0  0 0.87 0 0 0  0 0 0.78 0 0  0 0 0 1 0')
    for icon in ('school','upt'):
        data = base64.b64encode(Path(icon+'.png').read_bytes()).decode()
        Path(icon+'.svg').write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="180" height="120" viewBox="0 0 180 120">'
            f'<defs><filter id="light" color-interpolation-filters="sRGB"><feColorMatrix values="{matrix}"/></filter></defs>'
            f'<image width="180" height="120" filter="url(#light)" xlink:href="data:image/png;base64,{data}"/></svg>')
