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
requirements = python3==3.10,kivy==2.3.0,lunar-python,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.ndk = 25b
android.gradle_version = 7.5.1
android.buildtools = 33.0.2
android.accept_sdk_license = True
android.enable_androidx = True
android.archs = arm64-v8a,armeabi-v7a
