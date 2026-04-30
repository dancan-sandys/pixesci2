// PixeSci — ImageJ cell count macro
// Args: input_file output_dir
// Usage: ImageJ --headless --console -macro cell_count.ijm "input.tif output/"

args = getArgument();
parts = split(args, " ");
input = parts[0];
output_dir = parts[1];

open(input);
title = getTitle();

// Convert to 8-bit grayscale
run("8-bit");

// Background subtraction
run("Subtract Background...", "rolling=50");

// Threshold
setAutoThreshold("Default dark");
run("Convert to Mask");

// Fill holes and remove noise
run("Fill Holes");
run("Erode");
run("Dilate");

// Count particles
run("Set Measurements...", "area centroid perimeter shape integrated redirect=None decimal=3");
run("Analyze Particles...", "size=10-Infinity circularity=0.3-1.00 show=Outlines display summarize");

// Save results
output_file = output_dir + title + "_results.csv";
saveAs("Results", output_file);

// Save overlay image
selectWindow("Drawing of " + title);
overlay_file = output_dir + title + "_overlay.png";
saveAs("PNG", overlay_file);

print("PIXESCI_DONE cells=" + nResults + " output=" + output_file);
run("Quit");
