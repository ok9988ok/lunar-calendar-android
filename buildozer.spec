[buildozer]
log_level = 2
warn_on_root = False

[app]
title = 老黄历
package.name = laohuangli
package.domain = com.lunar
source.dir = .
source.include_exts = py,png,jpg,kv,json
version = 1.0.0
requirements = python3,kivy,lunar-python,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 34
android.minapi = 21
android.gradle_version = 8.0.0
android.ndk = 25b
android.accept_sdk_license = True
android.enable_androidx = True
android.archs = arm64-v8a,armeabi-v7a
p4a.branch = v2024.01.21
