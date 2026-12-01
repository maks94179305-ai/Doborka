#!/usr/bin/env python3
"""Ensure Android project has Kotlin for Capacitor 9 plugins."""
from pathlib import Path

root = Path("android")
if not root.is_dir():
    raise SystemExit("android/ missing")

var = root / "variables.gradle"
if var.exists():
    t = var.read_text()
    if "kotlinVersion" not in t and "kotlin_version" not in t:
        # insert inside ext { }
        if "ext {" in t:
            t = t.replace("ext {", "ext {\n    kotlinVersion = '2.0.21'", 1)
        else:
            t = t.rstrip() + "\n\next {\n    kotlinVersion = '2.0.21'\n}\n"
        var.write_text(t)
        print("variables.gradle: kotlinVersion added")
    else:
        print("variables.gradle: kotlin already")
else:
    var.write_text("ext {\n    minSdkVersion = 23\n    compileSdkVersion = 35\n    targetSdkVersion = 35\n    kotlinVersion = '2.0.21'\n}\n")
    print("variables.gradle created")

bg = root / "build.gradle"
t = bg.read_text()
if "kotlin-gradle-plugin" not in t:
    # Classic Capacitor root build.gradle with buildscript { dependencies { } }
    if "buildscript" in t and "dependencies {" in t:
        t = t.replace(
            "dependencies {",
            "dependencies {\n        classpath \"org.jetbrains.kotlin:kotlin-gradle-plugin:$kotlinVersion\"",
            1,
        )
        bg.write_text(t)
        print("build.gradle: kotlin classpath added")
    else:
        # Plugin DSL style — add to plugins block or inject buildscript
        inject = (
            "buildscript {\n"
            "    repositories {\n"
            "        google()\n"
            "        mavenCentral()\n"
            "    }\n"
            "    dependencies {\n"
            "        classpath \"org.jetbrains.kotlin:kotlin-gradle-plugin:2.0.21\"\n"
            "    }\n"
            "}\n\n"
        )
        bg.write_text(inject + t)
        print("build.gradle: buildscript+kotlin injected")
else:
    print("build.gradle: kotlin already")

print("kotlin fix ok")
