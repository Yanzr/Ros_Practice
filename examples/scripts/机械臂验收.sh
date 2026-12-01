#!/usr/bin/env bash
set -eo pipefail
export ROS_DOMAIN_ID=${LAB_DOMAIN_ID:-85}
logs=$(mktemp -d)
echo "Logs: $logs"
setsid ros2 launch mobile_lab arm.launch.py rviz:=false >"$logs/arm.log" 2>&1 &
arm=$!
trap 'kill -INT -- "-$arm" 2>/dev/null || true; wait || true' EXIT
python3 - <<'PY'
import math
import time
import rclpy
from rclpy.time import Time
from tf2_ros import Buffer, TransformListener, TransformException
rclpy.init()
node = rclpy.create_node('tip_check')
buffer = Buffer()
listener = TransformListener(buffer, node)
deadline = time.monotonic() + 15
while time.monotonic() < deadline:
    rclpy.spin_once(node, timeout_sec=0.2)
    try:
        tip = buffer.lookup_transform('pedestal', 'tip', Time()).transform.translation
    except TransformException:
        continue
    if math.dist((tip.x, tip.y), (0.6, 0.4)) < 1e-5:
        print(f'Tip: x={tip.x:.4f} y={tip.y:.4f}')
        break
else:
    raise SystemExit('Expected end effector at (0.6, 0.4)')
node.destroy_node()
rclpy.shutdown()
PY
