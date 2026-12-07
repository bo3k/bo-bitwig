package com.bo.mods.projectpanelplugins;

import bitwig.obf.cLt; // Bitwig's own row of the Plug-ins list
import bitwig.obf.cLy; // the project's Plug-ins panel (search field, Show All / Missing, the list, the missing note)
import bitwig.obf.dWb; // a vertical group of widgets
import bitwig.obf.dve; // a widget
import com.bitwig.flt.document.core.iface.bnq; // an entry of the Plug-ins list

/**
 * The hooks' bridges (named as the manifest's helper class).
 *
 * - cLy.MRY(project) builds the Plug-ins panel: an entry hook notes the panel, and the call that
 *   adds the last part (the missing plug-ins note) also adds the Delete Selected / Delete All bar.
 * - cLA.cfM(entry) makes a list row for an entry by calling cLy.cfM(entry): replaced by our row.
 * - cLy.cfM(filter) runs when the filter or the search text changes: the bar shows or hides.
 */
public final class ProjectPanelPluginsHooks {
    private ProjectPanelPluginsHooks() {}

    private static cLy building; // the panel being built (on the UI thread)

    public static void panelBuilding(cLy panel) {
        building = panel;
    }

    /** Replaces the panel's 4th group.add(widget): the note, then the bar. */
    public static void addLast(dWb group, dve note) {
        group.HL(note); // HL(widget): add it
        try {
            if (building != null) group.HL(ButtonBar.create(building));
        } catch (Throwable failure) {
            Mod.log("could not add the delete buttons", failure);
        }
    }

    /** Replaces the call that makes an entry's list row. */
    public static dve row(cLy panel, bnq entry) {
        try {
            return PluginRow.create(panel, entry);
        } catch (Throwable failure) {
            Mod.log("could not make a row; Bitwig's own is used", failure);
            return cLt.cfM(entry); // Bitwig's own row
        }
    }

    public static void filterChanged(cLy panel) {
        try {
            ButtonBar bar = Mod.bar(panel);
            if (bar != null) bar.stateChanged();
        } catch (Throwable failure) {
            Mod.log("could not follow the filter", failure);
        }
    }
}
