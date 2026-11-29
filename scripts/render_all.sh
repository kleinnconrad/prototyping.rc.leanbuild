#!/bin/bash
# The 16 pictures in renders/ (Conrad: 15 chosen ones, plus the first one without tyres). Run the four builds first:
#   python3 scripts/build.py out; python3 scripts/build_centre.py out_centre
#   python3 scripts/build_rear.py out_rear; python3 scripts/build_car.py out_car
# usage: bash scripts/render_all.sh [samples]           (~1 min per picture)
cd "$(dirname "$0")/.." || exit 1
SPP=${1:-56}
while read -r stl view file size; do
  [ -z "$stl" ] && continue
  python3 scripts/render.py "$stl" "renders/$file" "$view" "${size:-1600x1070}" "$SPP" > /dev/null 2>&1 \
    && echo "ok      renders/$file" || echo "FAILED  renders/$file ($view from $stl)"
done <<'LIST'
out_car/stl        car            car/1_car.png
out_car/stl        carbare        car/1_car_no_tyres.png
out_car/stl        cartop         car/2_top.png                 1070x1600
out_car/stl        carside        car/3_side.png
out_car/stl_steer  cartop         car/4_full_lock.png           1070x1600
out_car/stl        carrear        car/5_rear.png
out_car/stl        battery        car/6_battery.png
out/stl            hero           front_bulkhead/1_assembly.png
out/stl            exploded       front_bulkhead/2_exploded.png
out/stl            knuckle        front_bulkhead/3_knuckle.png
out/stl            steering       front_bulkhead/4_steering.png
out_centre/stl     centre         centre_section/1_assembly.png
out_centre/stl     centreexploded centre_section/2_exploded.png
out_rear/stl       rearhero       rear_section/1_assembly.png
out_rear/stl       rearexploded   rear_section/2_exploded.png
out_rear/stl       rearcarrier    rear_section/3_hub_carrier.png
LIST
