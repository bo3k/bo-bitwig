package com.bo.mods.masterbotoggle;

import bitwig.obf.aBW; // a window's project view
import bitwig.obf.aCp; // the project window
import bml.actions.ActionProvider;
import bml.actions.Actions;
import bml.api.Bml;

import java.lang.reflect.Method;

/**
 * "Toggle bo Master" (Panel Management, no key of its own): does what a click on bo Master's button in
 * the bottom bar does. bo Master is a side column of Framework: Panels; a click shows it alone, or hides
 * it when it is already shown alone. The framework's own "Show bo Master" only shows it.
 *
 * The click is the framework's Stack.clicked(settings, entry), which is not part of its API, so it is
 * reached by reflection (Layouts.of(profile).entry(mod, view), stackOf(entry), clicked(settings, entry):
 * the same calls the framework's PanelActions makes). If the framework changes, the action logs why and
 * does nothing.
 */
public final class MasterBoToggleActions implements ActionProvider {
    private static final Bml.Mod MOD = Bml.mod("master-bo-toggle");
    private static final String PANELS = "panel_management"; // Bitwig's own Panel Management category

    @Override
    public void declare(Actions actions) {
        actions.action("master_bo_toggle", "Toggle bo Master")
               .category(PANELS)
               .onRun(context -> toggle(context.widget()));
    }

    private static void toggle(Object window) {
        try {
            if (!(window instanceof aCp projectWindow)) return;
            aBW projectView = projectWindow.Dah(); // Dah(): its current project view
            if (projectView == null) return;
            ClassLoader loader = bml.panels.Panels.class.getClassLoader();
            Class<?> layouts = Class.forName("bml.panels.Layouts", true, loader);
            Class<?> stack = Class.forName("bml.panels.Stack", true, loader);
            Class<?> entryType = Class.forName("bml.panels.Stack$Entry", true, loader);

            Object layout = method(layouts, "of", Object.class).invoke(null, projectView.puu()); // puu(): the display profile
            if (layout == null) { MOD.log("no panel layout in this window"); return; }
            Object entry = method(layouts, "entry", String.class, String.class).invoke(layout, "master-bo", "master_bo");
            if (entry == null) { MOD.log("bo Master is not in this window's side columns"); return; }
            Object column = method(layouts, "stackOf", entryType).invoke(layout, entry);
            if (column == null) return;
            Method clicked = null;
            for (Method m : stack.getDeclaredMethods()) {
                if (m.getName().equals("clicked") && m.getParameterCount() == 2 && m.getParameterTypes()[1] == entryType) clicked = m;
            }
            if (clicked == null) { MOD.log("Framework: Panels has no Stack.clicked(settings, entry) any more"); return; }
            clicked.setAccessible(true);
            clicked.invoke(column, projectView.RDJ(), entry); // RDJ(): the window's view settings
        } catch (Throwable failure) {
            MOD.log("could not toggle bo Master", failure);
        }
    }

    private static Method method(Class<?> owner, String name, Class<?>... parameters) throws NoSuchMethodException {
        Method m = owner.getDeclaredMethod(name, parameters);
        m.setAccessible(true);
        return m;
    }
}
