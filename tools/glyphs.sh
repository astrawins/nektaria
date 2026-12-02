#!/bin/sh
# Γραμμικά σκίτσα του παλιού site → src/assets/img/g-<όνομα>.webp
# Τα PNG έχουν λευκό γέμισμα· εδώ το λευκό γίνεται διαφάνεια, ώστε το σκίτσο να δουλεύει ως μάσκα CSS
# και να παίρνει το χρώμα της παλέτας. Θέλει ffmpeg και cwebp.
set -e
cd "$(dirname "$0")/.."
I=content/img-src; O=src/assets/img; T=$(mktemp -d)
for p in 2019-01-plastiki-prosopo:prosopo 2019-01-plastiki-stithos:stithos 2019-01-plastiki-soma:soma \
         2019-01-mi-epemvatikes-texhnikes:enesima 2019-01-plastiki-xirourgikh:xeirourgiki \
         2019-01-therapeies-prosopou:derma 2019-04-therapia-laser-2:laser; do
  src="$I/${p%%:*}.png"; name="${p##*:}"
  flat="color=white:s=16x16,format=rgba[bg];[0]format=rgba[fg];[bg][fg]scale2ref[bg][fg];[bg][fg]overlay=shortest=1,format=gray"
  # πιο σκούρο σημείο της γραμμής, για να γίνει η γραμμή πλήρως αδιαφανής
  ymin=$(ffmpeg -v error -i "$src" -filter_complex "$flat,signalstats,metadata=print:key=lavfi.signalstats.YMIN:file=-" -f null - | sed -n 's/.*YMIN=//p' | head -1)
  ffmpeg -v error -y -i "$src" -filter_complex \
    "$flat,negate,lutyuv=y='clip(val*255/(255-$ymin),0,255)'[a];color=black:s=16x16[c];[c][a]scale2ref[c][a];[c][a]alphamerge" \
    -frames:v 1 "$T/$name.png"
  cwebp -quiet -lossless -exact "$T/$name.png" -o "$O/g-$name.webp"
  echo "g-$name.webp (ymin $ymin)"
done
rm -rf "$T"
