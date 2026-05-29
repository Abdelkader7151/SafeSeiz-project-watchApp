#!/bin/sh

#
# Gradle startup script for POSIX
#

APP_BASE_NAME=${0##*/}
APP_HOME=$(cd "${0%/*}" && pwd -P) || exit 1

CLASSPATH="$APP_HOME/gradle/wrapper/gradle-wrapper.jar"

if [ -n "$JAVA_HOME" ] && [ -x "$JAVA_HOME/bin/java" ]; then
  JAVACMD="$JAVA_HOME/bin/java"
else
  JAVACMD="java"
fi

exec "$JAVACMD" ${JAVA_OPTS:-} ${GRADLE_OPTS:-} "-Dorg.gradle.appname=$APP_BASE_NAME" -classpath "$CLASSPATH" org.gradle.wrapper.GradleWrapperMain "$@"

