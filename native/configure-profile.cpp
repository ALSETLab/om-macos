// SPDX-License-Identifier: BSD-3-Clause
#include <QCoreApplication>
#include <QDir>
#include <QFileInfo>
#include <QSettings>
#include <QTextStream>

int main(int argc, char **argv)
{
  QCoreApplication app(argc, argv);
  QSettings settings(QSettings::IniFormat, QSettings::UserScope, "openmodelica", "omedit");
  if (argc == 3) {
    if (!QDir().mkpath(QString::fromLocal8Bit(argv[2]))) return 1;
    settings.setValue("modelicaPath-1", QString::fromLocal8Bit(argv[1]));
    settings.setValue("workingDirectory", QString::fromLocal8Bit(argv[2]));
    settings.setValue("loadLatestModelica", false);
    settings.setValue("libraries/Modelica", "4.0.0");
    settings.sync();
    if (settings.status() != QSettings::NoError) return 1;
  } else if (argc != 1) {
    return 2;
  }
  QTextStream(stdout) << settings.fileName() << '\n';
  return 0;
}
