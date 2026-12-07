package com.bo.mods.projectpanelplugins;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

import bitwig.obf.Smw; // something with a display name (tracks, chains, devices)
import bitwig.obf.aBF; // a project's GUI side: the window's selections
import bitwig.obf.aBW; // a window's project view
import bitwig.obf.aCp; // the application's main window
import bitwig.obf.aFq; // the arranger's track list (scrolls a track into view)
import bitwig.obf.bid; // a track's device selection (as the device panel uses it)
import bitwig.obf.bjq; // the window's track selection (as the track headers use it)
import bitwig.obf.FAu; // a device chain
import bitwig.obf.aYz; // a window's device panel
import bitwig.obf.IIG; // a nested chain (a layer, a chain, an FX slot): shows or hides in the device panel
import bitwig.obf.dpN; // Bitwig's UI event loop
import bitwig.obf.iKU; // a track that holds a device chain (its cursor device)
import bitwig.obf.jsd; // a device in a chain
import com.bitwig.flt.app.CHR; // the application
import com.bitwig.flt.widget.core.device.htp; // a device chain in the device panel
import com.bitwig.flt.document.core.iface.RYd; // a channel: a track or a chain in a container device
import com.bitwig.flt.document.core.iface.WSA; // a track
import com.bitwig.flt.document.core.iface.bnq; // an entry of the project's Plug-ins list
import com.bitwig.flt.document.core.iface.iYN; // something with a select action (tracks)
import com.bitwig.flt.document.core.iface.pHd; // a project
import com.bitwig.flt.document.core.master.QYb; // the project's Plug-ins list (its entries)
import com.bitwig.flt.document.core.master.WWE; // a Plug-ins list entry (the plug-in instances that use it)
import com.bitwig.ramona.core.OLR; // a model object: its parent and its ancestors by type
import com.bitwig.ramona.core.cuN; // a model action
import com.bitwig.ramona.core.oDc; // a model object (parent link)

/** The project side: where a plug-in is used, selecting such a device, deleting devices. */
final class Project {
    private Project() {}

    static final String SEPARATOR = "  ›  "; // " › "

    /** Entries the user selected in the Plug-ins list (by entry; forgotten with it). */
    static final Map<Object, Boolean> SELECTED = Collections.synchronizedMap(new WeakHashMap<>());
    /** Entries the user unfolded. */
    static final Map<Object, Boolean> EXPANDED = Collections.synchronizedMap(new WeakHashMap<>());

    /** Device lines the user marked (a click; Shift/Ctrl-click adds or removes). */
    static final Map<Object, Boolean> MARKED = Collections.synchronizedMap(new WeakHashMap<>());
    private static int markVersion;

    static boolean marked(Object device) {
        return device != null && MARKED.containsKey(device);
    }

    /** Changes whenever the marks change (rows repaint on it). */
    static int markVersion() {
        return markVersion;
    }

    static void mark(Object device, boolean add) {
        if (add) {
            if (MARKED.remove(device) == null) MARKED.put(device, Boolean.TRUE);
        } else {
            MARKED.clear();
            MARKED.put(device, Boolean.TRUE);
        }
        markVersion++;
    }

    static void selectionChanged() {
        markVersion++;
    }

    static boolean selected(Object entry) {
        return entry != null && SELECTED.containsKey(entry);
    }

    static boolean expanded(Object entry) {
        return entry != null && EXPANDED.containsKey(entry);
    }

    static void setExpanded(Object entry, boolean on) {
        if (on) EXPANDED.put(entry, Boolean.TRUE); else EXPANDED.remove(entry);
    }

    /** The devices that use the entry's plug-in, in the order the project lists them. */
    static List<OLR> devices(bnq entry) {
        List<OLR> out = new ArrayList<>();
        if (!(entry instanceof WWE uses)) return out;
        List<?> instances;
        try {
            instances = uses.qoU(); // qoU(): the plug-in instances (the hosts inside the devices)
        } catch (Throwable failure) {
            return out;
        }
        if (instances == null) return out;
        for (Object o : instances) {
            if (!(o instanceof OLR instance)) continue;
            Object device = instance.IwV(jsd.class); // IwV(class): the nearest ancestor of that type
            OLR d = device instanceof OLR found ? found : instance;
            if (!out.contains(d)) out.add(d);
        }
        return out;
    }

    /** A device's place: track, chains and container devices down to it (its own name when renamed). */
    static String path(OLR device, String pluginName) {
        Deque<String> parts = new ArrayDeque<>();
        try {
            oDc o = device.K_(); // K_(): the parent
            int guard = 0;
            while (o != null && !(o instanceof pHd) && guard++ < 64) {
                boolean root = o instanceof RYd && !(o instanceof jsd) && o.IwV(RYd.class) == null; // the project's root group
                if (!root && (o instanceof jsd || o instanceof RYd) && o instanceof Smw named) {
                    String n = name(named);
                    if (!n.isEmpty() && !n.equals(parts.peekFirst())) parts.addFirst(n);
                }
                o = o.K_();
            }
            String own = device instanceof Smw named ? name(named) : "";
            if (!own.isEmpty() && !own.equals(pluginName)) parts.addLast(own);
        } catch (Throwable failure) {
            Mod.log("could not work out a device's place", failure);
        }
        return parts.isEmpty() ? "?" : String.join(SEPARATOR, parts);
    }

    private static String name(Smw named) {
        try {
            String n = named.aG_(); // aG_(): the display name
            return n == null ? "" : n.trim();
        } catch (Throwable failure) {
            return "";
        }
    }

    /** The window that shows the project. */
    static aBW window(pHd project) {
        try {
            CHR app = CHR.Grk();                 // Grk(): the application
            aBF gui = app.cfM(project);          // cfM(project): its GUI side
            aCp main = app.SQN();                // SQN(): the main window
            return gui != null && main != null ? main.cfM(gui) : null; // cfM(gui): the window's project view
        } catch (Throwable failure) {
            Mod.log("no window for the project", failure);
            return null;
        }
    }

    /**
     * Shows a device: selects its track (as a click on the track header: arranger, mixer and device
     * panel follow) and scrolls the arranger to it, then selects the device in the track's chain (as a
     * click on it in the device panel, which then shows it).
     */
    static void reveal(pHd project, OLR device) {
        Object holder = device.IwV(iKU.class); // the track whose chain holds it (through any containers)
        if (!(holder instanceof iKU track)) {
            Mod.log("reveal: the device is on no track");
            return;
        }
        aBW window = window(project);
        try {
            project.wIw().lYc().UNj(track); // the mixer's channel selection: the device panel shows its chain
        } catch (Throwable failure) {
            Mod.log("reveal: selecting the track's channel failed", failure);
        }
        try {
            cuN select = ((iYN) track).TgI(); // TgI(): the track's "select" action (declared by iYN)
            if (select != null) select.run();
        } catch (Throwable failure) {
            Mod.log("reveal: selecting the track failed", failure);
        }
        if (window != null) {
            try {
                aBF gui = window.Mph();       // Mph(): the window's selections
                bjq tracks = gui.Z1C();       // Z1C(): the track selection
                if (tracks != null) {
                    tracks.MRY(track);        // MRY(object): select only this
                    window.MRY(tracks);       // MRY(selection): the active selection
                }
                bid devices = gui.cfM(track); // cfM(track): the track's device selection
                if (devices != null) {
                    devices.MRY(device);
                    window.MRY(devices);
                }
            } catch (Throwable failure) {
                Mod.log("reveal: selecting the device failed", failure);
            }
            try {
                if (track instanceof WSA t) {
                    for (Object list : window.MRY(aFq.class, true)) ((aFq) list).MRY(t); // MRY(track): scroll it into view
                }
            } catch (Throwable failure) {
                Mod.log("reveal: scrolling the arranger failed", failure);
            }
        }
        try {
            track.fFM().wGc().UNj(device); // the track's cursor device (what a controller's "select in editor" sets)
        } catch (Throwable failure) {
            Mod.log("reveal: setting the cursor device failed", failure);
        }
        // nested (in an FX Layer's layer, a Chain, an instrument's FX slot ...): show each chain on the way,
        // outermost first, as a click on its "show chain" button does
        List<IIG> chains = new ArrayList<>();
        try {
            for (oDc o = device.K_(); o != null && o != track; o = o.K_()) if (o instanceof IIG nested) chains.add(0, nested);
            for (IIG c : chains) c.qm(); // qm(): show this nested chain in the device panel
        } catch (Throwable failure) {
            Mod.log("reveal: showing the nested chains failed", failure);
        }
        // then scroll the device panel to it, in the track's chain with its containers open. (Bitwig's own
        // "show in device chain" also selects the nested chain as the mixer's channel, which shows that
        // chain alone in the device panel: not wanted here.)
        if (device instanceof jsd d && window != null) {
            scrollLater(window, d, 0); // once the device panel shows the track and the opened chains
        }
    }

    private static final long[] TRIES_MS = {40, 80, 120, 200, 300, 450, 700, 1000, 1500};

    private static void scrollLater(aBW window, jsd device, int attempt) {
        if (attempt >= TRIES_MS.length) {
            Mod.log("reveal: the device panel doesn't show the device's chain");
            return;
        }
        dpN.TVZ().cfM(() -> dpN.TVZ().asyncExec(() -> { // a timer, then on the UI thread
            if (!scrollTo(window, device, attempt == TRIES_MS.length - 1)) scrollLater(window, device, attempt + 1);
        }), TRIES_MS[attempt]);
    }

    /**
     * Scrolls the device panel to the device: in the innermost chain the panel shows. When only an outer
     * chain shows (yet), it scrolls to the container device in it. True when the device itself was reached.
     */
    private static boolean scrollTo(aBW window, jsd device, boolean last) {
        try {
            aYz panel = window.LFv();                     // LFv(): the window's device panel
            if (panel == null) return false;
            OLR inChain = device;                         // the device, then each container on the way out
            for (oDc o = ((OLR) device).K_(); o != null; o = o.K_()) {
                if (o instanceof FAu chain) {
                    htp shown = panel.cfM(chain);         // cfM(chain): its widget in the device panel
                    if (shown != null && inChain instanceof jsd target) {
                        shown.FzB(target);                // FzB(device): scroll to it
                        boolean reached = target == device;
                        if (!reached && last) Mod.log("reveal: scrolled to the container; its chain isn't shown");
                        return reached || last;
                    }
                }
                if (o instanceof jsd container) inChain = container;
                if (o instanceof pHd) break;
            }
        } catch (Throwable failure) {
            Mod.log("reveal: scrolling the device panel failed", failure);
            return true;
        }
        return false;
    }

    /** The project's Plug-ins list entries. */
    static List<bnq> entries(pHd project) {
        List<bnq> out = new ArrayList<>();
        try {
            Object list = project.urM(); // urM(): the project's used plug-ins
            if (list instanceof QYb plugins) {
                for (Object o : plugins.dvk()) if (o instanceof bnq e) out.add(e); // dvk(): its entries
            }
        } catch (Throwable failure) {
            Mod.log("could not read the project's plug-ins", failure);
        }
        return out;
    }

    static boolean missing(bnq entry) {
        try {
            return entry.IwV(); // IwV(): the plug-in can't be found in the plug-in locations
        } catch (Throwable failure) {
            return false;
        }
    }

    static String name(bnq entry) {
        try {
            String n = entry.FzB(); // FzB(): the plug-in's name
            return n == null ? "" : n;
        } catch (Throwable failure) {
            return "";
        }
    }

    /** The devices the user selected (of missing plug-ins only, or of any): a selected plug-in's, and marked lines. */
    static List<OLR> selectedDevices(pHd project, boolean missingOnly) {
        List<OLR> out = new ArrayList<>();
        for (bnq e : entries(project)) {
            if (missingOnly && !missing(e)) continue;
            boolean whole = selected(e);
            for (OLR d : devices(e)) if ((whole || marked(d)) && !out.contains(d)) out.add(d);
        }
        return out;
    }

    /** Every device of a missing plug-in, or of any plug-in. */
    static List<OLR> allDevices(pHd project, boolean missingOnly) {
        List<OLR> out = new ArrayList<>();
        for (bnq e : entries(project)) if (!missingOnly || missing(e)) for (OLR d : devices(e)) if (!out.contains(d)) out.add(d);
        return out;
    }

    /** Deletes the devices, as one undo step. Returns how many. */
    static int delete(pHd project, Collection<OLR> chosen, String undoName) {
        List<OLR> devices = new ArrayList<>();
        for (OLR d : chosen) if (d instanceof jsd && !devices.contains(d)) devices.add(d);
        // a device inside another one that goes too: leave it to its container
        List<OLR> top = new ArrayList<>();
        for (OLR d : devices) {
            boolean inside = false;
            for (oDc o = d.K_(); o != null && !inside; o = o.K_()) inside = devices.contains(o);
            if (!inside) top.add(d);
        }
        if (top.isEmpty()) return 0;
        project.cfM(undoName, false);     // cfM(name, false): start an undo step
        try {
            project.MRY((Collection<?>) top); // MRY(objects): delete them (the Collection overload)
        } finally {
            project.cfM(false);           // cfM(false): end the undo step
        }
        SELECTED.clear();
        MARKED.clear();
        markVersion++;
        Mod.log(undoName + ": " + top.size() + " device(s)");
        return top.size();
    }
}
