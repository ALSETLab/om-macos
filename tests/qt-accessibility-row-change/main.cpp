// SPDX-License-Identifier: BSD-3-Clause
#include <QApplication>
#include <QAccessible>
#include <QStandardItemModel>
#include <QTreeView>
#include <QTableView>
#include <QTimer>
#include <QDebug>
#include <QtGui/private/qguiapplication_p.h>
#include <QtGui/private/qaccessiblecache_p.h>
#include <qpa/qplatformintegration.h>
#include <qpa/qplatformaccessibility.h>
#include <cstdio>
#include <cstdlib>

static void checkpoint(const char *message) { std::puts(message); std::fflush(stdout); }

// Controlled stale-cell fixture: models the valid-but-obsolete cell seen during
// ObjectDestroyed dispatch. This is not claimed as a natural OMEdit reproducer.
class StaleCell : public QAccessibleInterface, public QAccessibleTableCellInterface {
    QAccessibleInterface *owner;
public:
    explicit StaleCell(QAccessibleInterface *table) : owner(table) {}
    bool isValid() const override { return owner && owner->isValid(); }
    QObject *object() const override { return nullptr; }
    QAccessibleInterface *childAt(int,int) const override { return nullptr; }
    QAccessibleInterface *parent() const override { return owner; }
    QAccessibleInterface *child(int) const override { return nullptr; }
    int childCount() const override { return 0; }
    int indexOfChild(const QAccessibleInterface*) const override { return -1; }
    QString text(QAccessible::Text) const override { return QStringLiteral("obsolete cell"); }
    void setText(QAccessible::Text,const QString&) override {}
    QRect rect() const override { return {}; }
    QAccessible::Role role() const override { return QAccessible::Cell; }
    QAccessible::State state() const override { return {}; }
    void *interface_cast(QAccessible::InterfaceType type) override {
        return type==QAccessible::TableCellInterface ? static_cast<QAccessibleTableCellInterface*>(this) : nullptr;
    }
    bool isSelected() const override { return false; }
    QList<QAccessibleInterface*> columnHeaderCells() const override { return {}; }
    QList<QAccessibleInterface*> rowHeaderCells() const override { return {}; }
    int columnIndex() const override { return 0; }
    int rowIndex() const override { return 0; }
    int columnExtent() const override { return 1; }
    int rowExtent() const override { return 1; }
    QAccessibleInterface *table() const override { return owner; }
};
static int destroyedEvents = 0;
static void traceEvent(QAccessibleEvent *event) {
 if(event->type()==QAccessible::ObjectDestroyed) {
  ++destroyedEvents; auto *i=event->accessibleInterface(); auto *c=i?i->tableCellInterface():nullptr;
  std::printf("DESTROY: id=%u valid=%d row=%d column=%d\n",event->uniqueId(),i?i->isValid():false,c?c->rowIndex():-99,c?c->columnIndex():-99);std::fflush(stdout);
 }
 QGuiApplicationPrivate::platformIntegration()->accessibility()->notifyAccessibilityUpdate(event);
}

int main(int argc, char **argv)
{
    QCoreApplication::setLibraryPaths({QString::fromLocal8Bit(qgetenv("PROBE_PLUGIN_ROOT"))});
    QApplication app(argc, argv);
    const QString mode = argc > 1 ? QString::fromLocal8Bit(argv[1]) : QStringLiteral("tree");
    QStandardItemModel model;
    model.setColumnCount(2);
    for (int root = 0; root < 3; ++root) {
        auto *parent = new QStandardItem(QStringLiteral("Result %1").arg(root));
        model.appendRow({parent, new QStandardItem(QStringLiteral("root"))});
        for (int child = 0; child < 3; ++child) {
            auto *item = new QStandardItem(QStringLiteral("signal %1").arg(child));
            item->setCheckable(true);
            parent->appendRow({item, new QStandardItem(QStringLiteral("value"))});
        }
    }
    QTreeView tree;
    tree.setWindowTitle(QStringLiteral("Qt row-change accessibility regression"));
    tree.setModel(&model);
    tree.setHeaderHidden(true);
    tree.setSelectionBehavior(QAbstractItemView::SelectItems);
    tree.resize(640, 420);
    tree.expandAll();
    tree.show();
    QTimer::singleShot(0, &app, [&] {
        QAccessible::setActive(true);
        QAccessible::installUpdateHandler(traceEvent);
        QApplication::processEvents();
        if (!QAccessible::isActive()) { checkpoint("FAIL: accessibility inactive"); app.exit(2); return; }
        auto *iface = QAccessible::queryAccessibleInterface(&tree);
        auto *table = iface ? iface->tableInterface() : nullptr;
        if (!table) { checkpoint("FAIL: table interface absent"); app.exit(3); return; }
        checkpoint("ACTIVE: real Qt tree accessibility; no FMUs or OMEdit");
        if (mode.startsWith(QStringLiteral("stale-destroy"))) {
            auto *stale = new StaleCell(iface);
            auto id = QAccessible::registerAccessibleInterface(stale);
            if (mode.endsWith(QStringLiteral("materialized")) && !mode.endsWith(QStringLiteral("unmaterialized"))) {
                QAccessibleEvent focus(stale, QAccessible::Focus);
                QAccessible::updateAccessibility(&focus);
            }
            tree.setRootIndex(model.index(0,0,model.index(0,0)));
            QApplication::processEvents();
            std::printf("STALE_PRECONDITION: rows=%d cellRow=%d valid=%d\n",table->rowCount(),stale->rowIndex(),stale->isValid());std::fflush(stdout);
            if(table->rowCount()!=0) {app.exit(7);return;}
            QAccessible::deleteAccessibleInterface(id);
            if(QAccessible::accessibleInterface(id) || QAccessibleCache::instance()->elementForId(id)) {
                checkpoint("FAIL: destroyed cell remains cached");app.exit(8);return;
            }
            checkpoint("CLEANUP: Qt interface and native peer both absent");
        } else if (mode == QStringLiteral("root")) {
            auto *cell = table->cellAt(1, 0);
            auto id = QAccessible::uniqueId(cell);
            checkpoint("CACHED: Qt cell without native materialization");
            tree.setRootIndex(model.index(0, 0));
            QApplication::processEvents();
            tree.setRootIndex(model.index(0, 0, model.index(0, 0)));
            QApplication::processEvents();
            checkpoint("DELETE: cached cell after visible root changed");
            QAccessible::deleteAccessibleInterface(id);
        } else {
            for (int iteration = 0; iteration < 100; ++iteration) {
                tree.expandAll();
                QApplication::processEvents();
                const int rows = table->rowCount();
                if (rows != 12) { qCritical() << "FAIL rows" << rows; app.exit(4); return; }
                // Cache Qt cell interfaces as an accessibility traversal does.
                // A dying interface need not already have a native Cocoa element.
                for (int r = 0; r < rows; ++r) {
                    for (int c = 0; c < 2; ++c) {
                        auto *cell = table->cellAt(r, c);
                        if (!cell || !cell->isValid()) { app.exit(5); return; }
                        (void)QAccessible::uniqueId(cell);
                        if (mode == QStringLiteral("materialized")) {
                            QAccessibleEvent event(cell, QAccessible::Focus);
                            QAccessible::updateAccessibility(&event);
                        }
                    }
                }
                if (iteration == 0) checkpoint("CACHED: all expanded tree cells");
                tree.collapse(model.index(0, 0));
                QApplication::processEvents();
                tree.expand(model.index(0, 0));
                QApplication::processEvents();
                tree.collapseAll();
                QApplication::processEvents();
                if (table->rowCount() != 3) { app.exit(6); return; }
                if ((iteration + 1) % 10 == 0) {
                    std::printf("CYCLES: %d\n", iteration + 1); std::fflush(stdout);
                }
            }
        }
        tree.setRootIndex(QModelIndex());
        tree.expandAll(); QApplication::processEvents();
        auto *live = table->cellAt(1,0);
        if(!live || !live->isValid() || !live->state().checkable) {app.exit(9);return;}
        auto liveId=QAccessible::uniqueId(live);
        QAccessibleEvent focus(live,QAccessible::Focus);QAccessible::updateAccessibility(&focus);
        if(!QAccessibleCache::instance()->elementForId(liveId)) {checkpoint("FAIL: live native accessibility missing");app.exit(10);return;}
        auto *action=live->actionInterface();if(!action){app.exit(11);return;}
        bool selected=live->tableCellInterface()->isSelected();
        action->doAction(QAccessibleActionInterface::toggleAction());QApplication::processEvents();
        if(live->tableCellInterface()->isSelected()==selected) {checkpoint("FAIL: accessible selection action");app.exit(12);return;}
        checkpoint("POSITIVE: live native peer, focus, selection action, checkable state and accessibility active");
        std::printf("DESTROYED_COUNT: %d active=%d\n",destroyedEvents,QAccessible::isActive());
        checkpoint("PASS: completed row-change scenario with accessibility active");
        app.exit(0);
    });
    return app.exec();
}
