package com.bo.mods.projectpanelplugins;

import java.util.List;

import bitwig.obf.cLw; // the Plug-ins panel's filter: Show All or Missing
import bitwig.obf.cLy; // the project's Plug-ins panel
import bitwig.obf.drX; // a mouse gesture
import bitwig.obf.eoV; // a set of held modifier keys
import bitwig.obf.iok; // a colour
import com.bitwig.flt.document.core.iface.pHd; // a project
import com.bitwig.graphics.Hpk; // a font
import com.bitwig.graphics.SYo; // Bitwig's drawing surface

/**
 * Under the list: Delete Selected and Delete All. Each deletes, as one undo step, the selected devices
 * (of the selected plug-ins, and the marked device lines) or all of them: of missing plug-ins in the
 * Missing list, of any plug-in in Show All.
 */
final class ButtonBar extends Painted {
    private static final long HEIGHT = 32;  // layout units
    private static final long BUTTON_H = 20;
    private static final long PAD = 6;

    private final cLy panel;
    private double selX, allX, selW, allW, btnY, btnH;
    private int selectedCount = -1, missingCount = -1;
    private boolean wasShown, wasMissingTab;
    private static boolean geometryLogged;

    private ButtonBar(cLy panel) {
        this.panel = panel;
    }

    static ButtonBar create(cLy panel) {
        ButtonBar bar = new ButtonBar(panel);
        bar.H_(); // Bitwig's initialisation
        Mod.addBar(panel, bar);
        return bar;
    }

    private boolean shown() {
        return true; // in both lists: Show All (any plug-in) and Missing
    }

    /** The panel shows the Missing list: the buttons delete only devices of missing plug-ins. */
    private boolean missingTab() {
        try {
            return panel.Dah() == cLw.MRY; // Dah(): the filter; cLw.MRY: Missing
        } catch (Throwable failure) {
            return false;
        }
    }

    @Override
    long heightUnits() {
        return shown() ? HEIGHT : 0;
    }

    /** The filter or a selection changed. */
    void stateChanged() {
        relayoutIfNeeded();
    }

    @Override
    boolean poll() {
        boolean shown = shown();
        if (shown != wasShown) return true;
        if (!shown) return false;
        pHd project = panel.gfw();
        if (project == null) return false;
        boolean m = missingTab();
        int sel = Project.selectedDevices(project, m).size(), all = Project.allDevices(project, m).size();
        return m != wasMissingTab || sel != selectedCount || all != missingCount;
    }

    @Override
    void paint(SYo g, Hpk font, iok text, double ascent) {
        wasShown = shown();
        if (!wasShown) return;
        pHd project = panel.gfw(); // gfw(): the panel's project
        boolean m = missingTab();
        wasMissingTab = m;
        selectedCount = project == null ? 0 : Project.selectedDevices(project, m).size();
        missingCount = project == null ? 0 : Project.allDevices(project, m).size();
        double w = Sxo(), h = yiX(), pad = px(PAD);
        btnH = px(BUTTON_H);
        btnY = (h - btnH) / 2;
        String selLabel = selectedCount > 0 ? "Delete Selected (" + selectedCount + ")" : "Delete Selected";
        String allLabel = missingCount > 0 ? "Delete All (" + missingCount + ")" : "Delete All";
        selW = width(font, selLabel) + px(16);
        allW = width(font, allLabel) + px(16);
        selX = pad;
        allX = selX + selW + pad;
        if (allX + allW > w - pad) { // narrow: share the width
            double each = Math.max(0, (w - 3 * pad) / 2);
            selW = each;
            allW = each;
            allX = selX + selW + pad;
        }
        if (!geometryLogged) {
            geometryLogged = true;
            Mod.log("buttons: bar " + Math.round(w) + " x " + Math.round(h) + " px, Delete Selected at " + Math.round(selX)
                    + " (" + Math.round(selW) + " wide), Delete All at " + Math.round(allX) + " (" + Math.round(allW) + " wide)");
        }
        button(g, font, text, ascent, selX, selW, selLabel, selectedCount > 0);
        button(g, font, text, ascent, allX, allW, allLabel, missingCount > 0);
    }

    /** A button with Bitwig's face: a grey from light at the top to darker at the bottom. */
    private void button(SYo g, Hpk font, iok text, double ascent, double x, double w, String label, boolean enabled) {
        x = Math.round(x);
        double y = Math.round(btnY), bh = Math.round(btnH);
        w = Math.round(w);
        iok top = theme("Grey 6", iok.cfM(90, 90, 90)), bottom = theme("Grey 5", iok.cfM(73, 73, 73));
        int bands = (int) Math.max(1, bh);
        for (int k = 0; k < bands; k++) rect(g, x, y + k, w, 1, top.cfM(bottom, (float) (k / (double) Math.max(1, bands - 1)))); // mixed
        String s = fit(font, label, w - px(8));
        double tw = width(font, s);
        text(g, font, x + (w - tw) / 2, y + (bh + ascent) / 2 - 1, s, enabled ? text : text.cfM(0.45F));
    }

    // ---------- Mouse ----------

    @Override
    drX press(double x, double y, eoV mods, int clicks) {
        if (!shown()) return null;
        if (y < btnY || y >= btnY + btnH) return null;
        if (x >= selX && x < selX + selW) return new Act(() -> delete(false));
        if (x >= allX && x < allX + allW) return new Act(() -> delete(true));
        return null;
    }

    private void delete(boolean all) {
        pHd project = panel.gfw();
        if (project == null) return;
        boolean m = missingTab();
        List<com.bitwig.ramona.core.OLR> devices = all ? Project.allDevices(project, m) : Project.selectedDevices(project, m);
        if (devices.isEmpty()) return;
        try {
            Project.delete(project, devices, (all ? "Delete All " : "Delete Selected ") + (m ? "Missing Plug-ins" : "Plug-ins"));
        } catch (Throwable failure) {
            Mod.log("could not delete the missing plug-ins", failure);
        }
        jbi();
    }
}
