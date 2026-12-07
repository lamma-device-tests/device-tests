adb root || true
sleep 2
adb shell "echo 'chrome --no-first-run --disable-fre --no-default-browser-check' > /data/local/tmp/chrome-command-line; chmod 755 /data/local/tmp/chrome-command-line" || true
adb shell am set-debug-app --persistent com.android.chrome || true
adb shell getprop ro.product.model > out/$TAG-device.txt
adb shell wm size >> out/$TAG-device.txt
adb shell getprop ro.build.version.release >> out/$TAG-device.txt
adb shell screenrecord --time-limit 170 /sdcard/a.mp4 &
sleep 2
i=0
while IFS= read -r u; do
  [ -z "$u" ] && continue
  i=$((i+1))
  adb shell am start -a android.intent.action.VIEW -d "$u"
  sleep 15
  adb exec-out screencap -p > "out/$TAG-$i.png"
done < urls.txt
adb shell pkill -INT screenrecord || true
sleep 4
adb pull /sdcard/a.mp4 out/$TAG.mp4 || true
