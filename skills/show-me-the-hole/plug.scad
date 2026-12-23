// Cosmetic hole cover only. Print flat cap down. No load-bearing use.
// openscad -D d=4 -o out.stl plug.scad
d = 4.0; // only input: nominal hole diameter (mm)
// Provisional dimensions, not a verified fit. Positive allowance reduces stem diameter.
cap_diameter = 7.0;
cap_height = 1.2;
stem_length = 8.0;
fit_allowance = 0.0;

module plug(r, R, h, H) {
    // Single radial section with a bevel at the bed and a tapered lead-in.
    rotate_extrude($fn=96)
        polygon([[0,0], [R-0.3,0], [R,0.3], [R,h],
                 [r,h], [r,H-0.8], [r-0.5,H], [0,H]]);
}
sample(d);

// Reuse the same geometry in a multi-part print.
module sample(d) {
    assert(is_num(d) && d >= 3 && d <= 5, "Hole diameter must be 3 to 5 mm");
    plug((d-fit_allowance)/2, cap_diameter/2, cap_height, cap_height+stem_length);
}
