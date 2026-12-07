adb root || true
sleep 2
adb shell "echo 'chrome --no-first-run --disable-fre --no-default-browser-check --disable-features=Translate' > /data/local/tmp/chrome-command-line; chmod 755 /data/local/tmp/chrome-command-line" || true
adb shell pm grant com.android.chrome android.permission.POST_NOTIFICATIONS || true
adb shell am set-debug-app --persistent com.android.chrome || true
adb shell getprop ro.product.model > out/$TAG-device.txt
adb shell wm size >> out/$TAG-device.txt
adb shell getprop ro.build.version.release >> out/$TAG-device.txt
adb shell am force-stop com.android.chrome || true
adb shell am start -a android.intent.action.VIEW -d about:blank com.android.chrome
for i in $(seq 1 20); do
  if adb shell cat /proc/net/unix | grep -q chrome_devtools_remote; then break; fi
  sleep 3
done
adb forward tcp:9222 localabstract:chrome_devtools_remote
sleep 2
adb shell screenrecord --time-limit 180 /sdcard/a.mp4 &
sleep 2
python3 scripts/droid2.py 2>&1 | tail -30 | tee out/$TAG-droid-log.txt || echo "droid2.py failed"
adb exec-out screencap -p > out/$TAG-final-screen.png
adb shell pkill -INT screenrecord || true
sleep 4
adb pull /sdcard/a.mp4 out/$TAG.mp4 || true
