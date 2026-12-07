package com.bo.mods.projectpanelplugins;

import bitwig.obf.dJH; // a mouse press, as a gesture receives it
import bitwig.obf.dmO; // a callback before each display frame
import bitwig.obf.dns; // a widget, as Bitwig types it
import bitwig.obf.dpM; // a display frame
import bitwig.obf.dpN; // Bitwig's UI event loop
import bitwig.obf.drX; // a mouse gesture (press, drag, release)
import bitwig.obf.drd; // a subscription to the display frames
import bitwig.obf.dve; // a widget
import bitwig.obf.eeY; // a theme colour
import bitwig.obf.eoV; // a set of held modifier keys
import bitwig.obf.eoW; // a mouse button
import bitwig.obf.iok; // a colour
import com.bitwig.base.geom.tfK; // a widget size (width, height) in layout units
import com.bitwig.graphics.Hpk; // a font
import com.bitwig.graphics.SYo; // Bitwig's drawing surface

/**
 * A widget that draws itself (as bo Master's): a fixed height in layout units, any width. It reads
 * its state once per display frame while it is in a window and repaints when that changed.
 */
abstract class Painted extends dve {
    static final iok ACCENT = iok.cfM(255, 131, 18); // Bitwig's orange, if the theme has no accent

    private drd frames;
    private boolean subscribing;
    private long heightUnits = -1;

    /** The height in layout units (1 = 1 px at 100 %). */
    abstract long heightUnits();

    /** Once per display frame while shown: true when it must repaint. */
    abstract boolean poll();

    abstract void paint(SYo g, Hpk font, iok text, double ascent);

    /** A press of the main button here: the gesture it starts, or null. */
    abstract drX press(double x, double y, eoV mods, int clicks);

    private static boolean pressLogged;

    /**
     * Which gesture a press here would start (Bitwig asks on a press and on pointer moves). It is
     * declared here, in the class that extends Bitwig's widget directly: BML renames a mod's override
     * of a Bitwig method only there, not in a subclass of the mod's own class.
     */
    @Override
    public drX MRY(eoW button, double x, double y, eoV mods, int clicks) {
        if (button != eoW.cfM) return null; // eoW.cfM: the main button
        try {
            if (!pressLogged) { pressLogged = true; Mod.log("presses arrive (" + getClass().getSimpleName() + ")"); }
            return press(x, y, mods, clicks);
        } catch (Throwable failure) {
            Mod.log("could not handle a click", failure);
            return null;
        }
    }

    // ---------- Sizes: its height, any width ----------

    @Override
    public tfK iH_() { // the preferred size
        return new tfK(80, currentHeight());
    }

    @Override
    public tfK mL_() { // the minimum size
        return new tfK(0, currentHeight());
    }

    @Override
    public tfK nj_() { // the maximum size
        return new tfK(Long.MAX_VALUE / 4, currentHeight());
    }

    private long currentHeight() {
        long h = Math.max(0, heightUnits());
        heightUnits = h;
        return h;
    }

    /** Lays it out again when its height changed. */
    final void relayoutIfNeeded() {
        if (heightUnits() != heightUnits) {
            iQ_(); // forget the cached sizes and tell the parent
            oQi();
        }
        jbi(); // repaint
    }

    @Override
    public dve MJ() {
        return this; // Bitwig's typed self
    }

    @Override
    public dns UZr() {
        return this; // Bitwig's typed self
    }

    // ---------- Display frames ----------

    private final dmO tick = new dmO() {
        @Override
        public void aboutToPaint(dpM frame) {
            onFrame();
        }
    };

    private void onFrame() {
        try {
            if (!ZTl()) { // ZTl(): in a window
                stopFrames();
                return;
            }
            if (poll()) relayoutIfNeeded();
        } catch (Throwable failure) {
            stopFrames();
            Mod.log("stopped reading the plug-ins", failure);
        }
    }

    final void startFrames() {
        if (frames != null || subscribing) return;
        subscribing = true;
        dpN.TVZ().asyncExec(() -> { // after the current paint
            subscribing = false;
            try {
                if (frames == null && ZTl()) frames = drd.cfM(tick, this); // this window's display frames
            } catch (Throwable failure) {
                Mod.log("no display frames", failure);
            }
        });
    }

    private void stopFrames() {
        if (frames != null) {
            frames.cfM(); // unsubscribes
            frames = null;
        }
    }

    @Override
    public void iy_() {
        stopFrames(); // disposed
        super.iy_();
    }

    // ---------- Painting ----------

    @Override
    public void cfM(SYo g) {
        startFrames();
        try {
            Hpk font = kI_().cfM(MrC(), this); // the widget's font (as a label's)
            iok text = e3y().cfM(this);        // the theme's text colour
            double ascent = font.cfM().cfM();  // the font's ascent
            g.qoU();                           // save
            g.cfM(font);
            paint(g, font, text, ascent);
            g.ucQ();                           // restore
        } catch (Throwable failure) {
            Mod.log("could not draw", failure);
        }
    }

    final iok theme(String name, iok fallback) {
        try {
            eeY colour = jl_().BAa().cfM(name); // jl_(): the theme; BAa(): its colours; cfM: by name
            return colour != null ? colour.cfM(this) : fallback;
        } catch (Throwable failure) {
            return fallback;
        }
    }

    final double px(long units) {
        return eLY(units); // layout units to pixels (UI scale)
    }

    static void rect(SYo g, double x, double y, double w, double h, iok colour) {
        if (w <= 0 || h <= 0) return;
        g.MRY(x, y, w, h);
        g.Hnt(colour);
        g.wGc(); // fill
    }

    static void strokeRect(SYo g, double x, double y, double w, double h, iok colour) {
        g.MRY(x, y, w, h);
        g.Hnt(colour);
        g.IwV(1);
        g.hbP(); // stroke
    }

    static double text(SYo g, Hpk font, double x, double baseline, String s, iok colour) {
        g.cfM(x, baseline, s, colour);
        return x + font.cfM(s).IwV();
    }

    static double width(Hpk font, String s) {
        return font.cfM(s).IwV();
    }

    /** The text, cut with an ellipsis to fit a width. */
    static String fit(Hpk font, String s, double width) {
        if (width <= 0) return "";
        if (font.cfM(s).IwV() <= width) return s;
        String dots = "…";
        int n = s.length();
        while (n > 0 && font.cfM(s.substring(0, n) + dots).IwV() > width) n--;
        return n == 0 ? "" : s.substring(0, n) + dots;
    }

    /** A small triangle: pointing right (closed) or down (open). */
    static void triangle(SYo g, double cx, double cy, double size, boolean open, iok colour) {
        double s = size / 2;
        if (open) {
            g.MRY(cx - s, cy - s * 0.55);
            g.cfM(cx + s, cy - s * 0.55);
            g.cfM(cx, cy + s * 0.65);
            g.cfM(cx - s, cy - s * 0.55);
        } else {
            g.MRY(cx - s * 0.55, cy - s);
            g.cfM(cx + s * 0.65, cy);
            g.cfM(cx - s * 0.55, cy + s);
            g.cfM(cx - s * 0.55, cy - s);
        }
        g.Hnt(colour);
        g.wGc();
    }

    /** A click that does one thing on the real press. */
    final class Act extends drX {
        private final Runnable action;
        private boolean pressed;

        Act(Runnable action) {
            this.action = action;
        }

        @Override
        public void cfM(dJH press) {
            if (pressed) return;
            pressed = true;
            try {
                Mod.log("click: " + Painted.this.getClass().getSimpleName());
                action.run();
                relayoutIfNeeded();
            } catch (Throwable failure) {
                Mod.log("could not handle a click", failure);
            }
        }
    }
}
