import re, pathlib

p = pathlib.Path("android/app/build.gradle.kts")
s = p.read_text()

s = s.replace('applicationId = "com.xametranslator.xametranslator"', 'applicationId = "com.xametranslator.app"')
s = re.sub(r"minSdk\s*=\s*flutter\.minSdkVersion", "minSdk = 24", s)

props = (
    'val keystoreProperties = java.util.Properties()\n'
    'val keystorePropertiesFile = rootProject.file("key.properties")\n'
    'if (keystorePropertiesFile.exists()) {\n'
    '    keystoreProperties.load(java.io.FileInputStream(keystorePropertiesFile))\n'
    '}\n\n'
)
s = s.replace("android {", props + "android {", 1)

signing = (
    '    signingConfigs {\n'
    '        create("release") {\n'
    '            keyAlias = keystoreProperties["keyAlias"] as String?\n'
    '            keyPassword = keystoreProperties["keyPassword"] as String?\n'
    '            storeFile = keystoreProperties["storeFile"]?.let { file(it) }\n'
    '            storePassword = keystoreProperties["storePassword"] as String?\n'
    '        }\n'
    '    }\n\n'
)
s = s.replace("    buildTypes {", signing + "    buildTypes {", 1)
s = s.replace('signingConfig = signingConfigs.getByName("debug")', 'signingConfig = signingConfigs.getByName("release")')
p.write_text(s)

assert 'applicationId = "com.xametranslator.app"' in s, "applicationId not patched"
assert 'create("release")' in s, "signingConfigs not injected"
assert 'getByName("release")' in s, "release signing not wired"
assert "minSdk = 24" in s, "minSdk not patched"

m = pathlib.Path("android/app/src/main/AndroidManifest.xml")
m.write_text(m.read_text().replace('android:label="xametranslator"', 'android:label="XameTranslator"'))

pb = pathlib.Path("ios/Runner.xcodeproj/project.pbxproj")
pb.write_text(pb.read_text().replace("com.xametranslator.xametranslator", "com.xametranslator.app"))

pl = pathlib.Path("ios/Runner/Info.plist")
pl.write_text(pl.read_text().replace("<string>Xametranslator</string>", "<string>XameTranslator</string>"))

print("Patched OK")
