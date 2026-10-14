from pathlib import Path
import klayout.db as db
import klayout.lay as lay
root = Path(__file__).resolve().parent
layout = db.Layout()
layout.read(str(root / "layout/tt_um_example.gds"))
view = lay.LayoutView()
view.show_layout(layout, False)
view.load_layer_props("/home/dev/opt/asic-tools/pdk/ihp-sg13cmos5l/libs.tech/klayout/tech/sg13cmos5l.lyp")
view.max_hier()
view.zoom_fit()
view.save_image(str(root / "layout-preview.png"), 1400, 800)
print("Saved layout-preview.png; dimensions in micrometres:", layout.top_cell().dbbox())
