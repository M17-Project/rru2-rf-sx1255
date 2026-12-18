"""KiKit tabs plugin for the JLCPCB panel: full tabs (V-cuts) that keep the cutouts.

KiKit "full" tabs fill the panel up to the convex hull of the boards. That also
fills the cutouts at the board edge of an M.2 card: the key slot, the shoulders
beside the gold fingers and the half-circle notch for the screw. This plugin
makes the full tabs and then removes, for each board, the area between its
bounding box and its outline again.
"""
from kikit.plugin import TabsPlugin
from shapely.geometry import Polygon, box
from shapely.ops import unary_union


class FullTabsKeepCutouts(TabsPlugin):
    def buildTabs(self, panel):
        tabs = self.preset["tabs"]
        cuts = panel.buildFullTabs(tabs.get("cutout", 0), tabs.get("patchcorners", True))
        cutouts = []
        for s in panel.substrates:
            geoms = getattr(s.substrates, "geoms", [s.substrates])
            for g in geoms:
                cutouts.append(box(*g.bounds).difference(Polygon(g.exterior)))
        panel.boardSubstrate.cut(unary_union(cutouts))
        return cuts
