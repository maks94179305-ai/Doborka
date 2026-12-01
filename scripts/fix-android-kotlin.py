#!/usr/bin/env python3
"""Ensure Android project has Kotlin for Capacitor 9 plugins."""
from pathlib import Path

KOTLIN = "2.0.21"
root = Path("android")
if not root.is_dir():
    raise SystemExit("android/ missing")

var = root / "variables.gradle"
if var.exists():
    t = var.read_text()
    if "kotlinVersion" not in t and "kotlin_version" not in t:
        if "ext {" in t:
            t = t.replace("ext {", f"ext {{\n    kotlinVersion = '{KOTLIN}'", 1)
        else:
            t = t.rstrip() + f"\n\next {{\n    kotlinVersion = '{KOTLIN}'\n}}\n"
        var.write_text(t)
        print("variables.gradle: kotlinVersion added")
    else:
        print("variables.gradle: kotlin already")
else:
    var.write_text(
        "ext {\n"
        "    minSdkVersion = 23\n"
        "    compileSdkVersion = 35\n"
        "    targetSdkVersion = 35\n"
        f"    kotlinVersion = '{KOTLIN}'\n"
        "}\n"
    )
    print("variables.gradle created")

bg = root / "build.gradle"
t = bg.read_text()
if "kotlin-gradle-plugin" not in t:
    line = f'        classpath "org.jetbrains.kotlin:kotlin-gradle-plugin:{KOTLIN}"'
    if "buildscript" in t and "dependencies {" in t:
        t = t.replace("dependencies {", "dependencies {\n" + line, 1)
        bg.write_text(t)
        print("build.gradle: kotlin classpath added")
    else:
        inject = (
            "buildscript {\n"
            "    repositories {\n"
            "        google()\n"
            "        mavenCentral()\n"
            "    }\n"
            "    dependencies {\n"
            f'        classpath "org.jetbrains.kotlin:kotlin-gradle-plugin:{KOTLIN}"\n'
            "    }\n"
            "}\n\n"
        )
        bg.write_text(inject + t)
        print("build.gradle: buildscript+kotlin injected")
else:
    print("build.gradle: kotlin already")

print("kotlin fix ok")
