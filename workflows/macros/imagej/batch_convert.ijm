// PixeSci — ImageJ batch format conversion macro
// Args: input_dir output_dir output_format
// output_format: TIFF, PNG, JPEG, BMP

args = getArgument();
parts = split(args, " ");
input_dir = parts[0];
output_dir = parts[1];
fmt = (parts.length > 2) ? parts[2] : "TIFF";

ext_map = newArray("TIFF=.tif", "PNG=.png", "JPEG=.jpg", "BMP=.bmp");
ext = ".tif";
for (i = 0; i < ext_map.length; i++) {
    kv = split(ext_map[i], "=");
    if (kv[0] == fmt) ext = kv[1];
}

list = getFileList(input_dir);
count = 0;
for (i = 0; i < list.length; i++) {
    if (endsWith(list[i], ".tif") || endsWith(list[i], ".czi") ||
        endsWith(list[i], ".lif") || endsWith(list[i], ".nd2")) {
        open(input_dir + list[i]);
        title = File.nameWithoutExtension;
        saveAs(fmt, output_dir + title + ext);
        close();
        count++;
    }
}
print("PIXESCI_DONE converted=" + count);
run("Quit");
