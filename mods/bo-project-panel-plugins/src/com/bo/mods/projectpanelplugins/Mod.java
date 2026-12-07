package com.bo.mods.projectpanelplugins;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

import bml.api.Bml;

/** The mod: its log and its open widgets. */
final class Mod {
    private Mod() {}

    static final Bml.Mod MOD = Bml.mod("bo-project-panel-plugins");

    static void log(String message) {
        MOD.log(message);
    }

    static void log(String message, Throwable failure) {
        MOD.log(message, failure);
    }

    /** The button bars, by the Plug-ins panel widget they are in. */
    private static final Map<Object, ButtonBar> BARS = Collections.synchronizedMap(new WeakHashMap<>());

    static void addBar(Object panel, ButtonBar bar) {
        if (panel != null) BARS.put(panel, bar);
    }

    static ButtonBar bar(Object panel) {
        return panel == null ? null : BARS.get(panel);
    }

    /** Repaints every bar (a selection changed: the buttons' state follows). */
    static void repaintBars() {
        List<ButtonBar> bars;
        synchronized (BARS) {
            bars = new ArrayList<>(BARS.values());
        }
        for (ButtonBar b : bars) {
            try {
                b.stateChanged();
            } catch (Throwable failure) {
                log("could not repaint the buttons", failure);
            }
        }
    }
}
