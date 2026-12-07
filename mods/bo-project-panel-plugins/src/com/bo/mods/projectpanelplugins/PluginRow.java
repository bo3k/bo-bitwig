package com.bo.mods.projectpanelplugins;

import java.util.ArrayList;
import java.util.List;

import bitwig.obf.cLy; // the project's Plug-ins panel (search, Show All / Missing, the list)
import bitwig.obf.drX; // a mouse gesture
import bitwig.obf.eoV; // a set of held modifier keys
import bitwig.obf.iok; // a colour
import com.bitwig.flt.document.core.iface.bnq; // an entry of the Plug-ins list
import com.bitwig.flt.document.core.iface.pHd; // a project
import com.bitwig.graphics.BrJ; // a loaded icon
import com.bitwig.graphics.Hpk; // a font
import com.bitwig.graphics.SYo; // Bitwig's drawing surface
import com.bitwig.ramona.core.OLR; // a model object

/**
 * A row of the Plug-ins list: a triangle, the missing mark, the plug-in's name and how often it is
 * used. Unfolded, a line per device that uses it: its track, chains and container devices. A click
 * on such a line selects the device (and its track) and scrolls to it.
 *
 * A click on the name selects the row (Ctrl/Cmd-click adds or removes it), for Delete Selected;
 * a double-click or a click on the triangle unfolds it.
 */
final class PluginRow extends Painted {
    static final long LINE = 24;         // a line's height, in layout units (as the panel lays out: unscaled)
    private static final long TRIANGLE = 20; // the triangle's column
    private static final long MARK = 14;     // the missing mark's column
    private static final long INDENT = 34;   // the device lines' indent

    private final cLy panel;
    private final bnq entry;

    // the state last painted (polled each frame)
    private boolean wasSelected, wasExpanded;
    private int count = -1;
    private List<OLR> devices = new ArrayList<>();
    private List<String> paths = new ArrayList<>();
    private String pathKey = "";
    private int frame;

    private PluginRow(cLy panel, bnq entry) {
        this.panel = panel;
        this.entry = entry;
    }

    static PluginRow create(cLy panel, bnq entry) {
        PluginRow row = new PluginRow(panel, entry);
        row.refresh();
        row.H_(); // Bitwig's initialisation
        return row;
    }

    /** A line's height in pixels: the height the panel gave the row, shared by its lines. */
    private double lineHeight() {
        int lines = 1 + (expanded() ? Math.max(1, devices.size()) : 0);
        double h = yiX();
        return h > 0 ? h / lines : px(LINE);
    }

    private int wasMarked = -1;

    private boolean expanded() {
        return Project.expanded(entry);
    }

    @Override
    long heightUnits() {
        return LINE * (1 + (expanded() ? Math.max(1, devices.size()) : 0));
    }

    /** Reads the devices and their places again; true when anything shown changed. */
    private boolean refresh() {
        List<OLR> now = Project.devices(entry);
        boolean changed = now.size() != count || !now.equals(devices);
        devices = now;
        count = now.size();
        if (expanded()) {
            String name = Project.name(entry);
            List<String> p = new ArrayList<>(now.size());
            for (OLR d : now) p.add(Project.path(d, name));
            String key = String.join("\n", p);
            if (!key.equals(pathKey)) changed = true;
            paths = p;
            pathKey = key;
        }
        return changed;
    }

    @Override
    boolean poll() {
        boolean repaint = false;
        boolean sel = Project.selected(entry), exp = expanded();
        if (sel != wasSelected || exp != wasExpanded || Project.markVersion() != wasMarked || (exp && Project.markVersion() != wasMarked)) repaint = true;
        if (exp != wasExpanded || ++frame % 15 == 0) repaint |= refresh(); // the devices: four times a second
        return repaint;
    }

    @Override
    void paint(SYo g, Hpk font, iok text, double ascent) {
        double w = Sxo(), line = lineHeight();
        boolean sel = Project.selected(entry), exp = expanded();
        wasSelected = sel;
        wasExpanded = exp;
        wasMarked = Project.markVersion();
        if (exp && paths.size() != devices.size()) refresh();
        iok accent = theme("Accent (default)", ACCENT);
        double base = (line + ascent) / 2 - 1;
        // the triangle (no devices: none)
        if (count > 0) triangle(g, px(TRIANGLE) / 2 + px(2), line / 2, px(7), exp, exp ? accent : text.cfM(0.6F)); // unfolded: orange
        double x = px(TRIANGLE);
        boolean missing = Project.missing(entry);
        if (missing) paintMark(g, x, line);
        x += px(MARK) + px(2);
        String countText = count > 1 ? String.valueOf(count) : "";
        double countW = countText.isEmpty() ? 0 : width(font, countText) + px(10);
        text(g, font, x, base, fit(font, Project.name(entry), w - x - countW - px(4)), sel ? accent : missing ? text.cfM(0.75F) : text);
        if (!countText.isEmpty()) text(g, font, w - countW + px(2), base, countText, text.cfM(0.45F));
        if (!exp) return;
        iok dim = text.cfM(0.7F);
        if (devices.isEmpty()) {
            text(g, font, px(INDENT), line + base, "Not used on any track", text.cfM(0.4F));
            return;
        }
        for (int i = 0; i < paths.size(); i++) {
            double y = line * (i + 1);
            g.MRY(px(INDENT) - px(10), y + line / 2 - px(1), px(3), px(3)); // a dot in front of each place
            g.Hnt(text.cfM(0.35F));
            g.wGc();
            boolean marked = Project.marked(devices.get(i));
            text(g, font, px(INDENT), y + base, fit(font, paths.get(i), w - px(INDENT) - px(4)), marked ? accent : dim);
        }
    }

    private BrJ icon;
    private double iconScale;

    /** The missing mark: Bitwig's status icon in red, as its own list shows it. */
    private void paintMark(SYo g, double x, double line) {
        iok red = theme("Red", iok.cfM(235, 64, 52));
        double scale = px(1000) / 1000.0;
        if (icon == null || scale != iconScale) {
            iconScale = scale;
            try {
                icon = kI_().cfM("browser/browser_status_indication.svg", scale); // one of Bitwig's icons, at this scale
            } catch (Throwable failure) {
                icon = null;
            }
        }
        g.Hnt(red);
        if (icon != null) {
            icon.cfM(g, x + (px(MARK) - icon.IwV()) / 2, (line - icon.UNj()) / 2); // IwV/UNj: its width and height
        } else {
            double r = px(3);
            g.MRY(x + px(MARK) / 2 - r, line / 2 - r, 2 * r, 2 * r);
            g.wGc();
        }
    }

    // ---------- Mouse ----------

    @Override
    drX press(double x, double y, eoV mods, int clicks) {
        try {
            double line = lineHeight();
            int index = (int) Math.floor(y / line);
            if (index <= 0) {
                if (count > 0 && x < px(TRIANGLE)) return new Act(this::toggle);
                if (count > 0 && clicks >= 1) return new Act(this::toggle); // clicks: extra clicks (1: a double-click)
                boolean add = mods != null && (mods.cfM() || mods.equals(eoV.lYc)); // Shift (cfM()), or Ctrl/Cmd alone: add or remove
                return new Act(() -> select(add));
            }
            int device = index - 1;
            if (expanded() && device >= 0 && device < devices.size()) {
                OLR d = devices.get(device);
                if (clicks >= 1) return new Act(() -> reveal(d)); // a double-click goes there
                boolean add = mods != null && (mods.cfM() || mods.equals(eoV.lYc)); // Shift or Ctrl/Cmd: add or remove
                return new Act(() -> { Project.mark(d, add); Mod.repaintBars(); }); // a click marks the line
            }
        } catch (Throwable failure) {
            Mod.log("could not handle a click", failure);
        }
        return null;
    }

    private void toggle() {
        Project.setExpanded(entry, !expanded());
        refresh();
    }

    private void select(boolean add) {
        if (add) {
            if (Project.selected(entry)) Project.SELECTED.remove(entry);
            else Project.SELECTED.put(entry, Boolean.TRUE);
        } else {
            Project.SELECTED.clear();
            Project.MARKED.clear();
            Project.SELECTED.put(entry, Boolean.TRUE);
        }
        Project.selectionChanged();
        Mod.repaintBars();
    }

    private void reveal(OLR device) {
        pHd project = panel.gfw(); // gfw(): the panel's project
        if (project == null) return;
        Project.reveal(project, device);
    }
}
