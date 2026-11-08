#include <QApplication>
#include <QFile>
#include <QDirIterator>
#include <QDebug>
#include <QTimer>
#include <QWebEnginePage>
#include <QWebEngineProfile>
// Retrieve the attribution resource actually delivered by the bundled engine.
// No external URL, renderer-isolation override, or user profile is used.
int main(int argc, char **argv) {
  QApplication app(argc, argv);
  if (argc != 2) return 2;
  QWebEngineProfile profile;
  QWebEnginePage page(&profile);
  const QString destination = QString::fromLocal8Bit(argv[1]);
  QDirIterator resources(QStringLiteral(":"), QDirIterator::Subdirectories);
  while (resources.hasNext()) {
    const QString name = resources.next();
    if (name.contains("credits", Qt::CaseInsensitive)) {
      qInfo() << "CREDITS_RESOURCE:" << name;
      QFile input(name), output(destination);
      if (input.open(QIODevice::ReadOnly) && output.open(QIODevice::WriteOnly)) {
        const QByteArray bytes = input.readAll();
        if (bytes.contains("Chromium")) { output.write(bytes); return 0; }
      }
    }
  }
  QObject::connect(&page, &QWebEnginePage::loadFinished, &app, [&](bool ok) {
    if (!ok) { app.exit(3); return; }
    page.toHtml([&](const QString &html) {
      QFile file(destination);
      if (!html.contains("Chromium", Qt::CaseInsensitive) || !file.open(QIODevice::WriteOnly)) {
        app.exit(4); return;
      }
      file.write(html.toUtf8()); file.close(); app.exit(0);
    });
  });
  QTimer::singleShot(30000, &app, [&]() { app.exit(5); });
  page.load(QUrl("chrome://credits"));
  return app.exec();
}
