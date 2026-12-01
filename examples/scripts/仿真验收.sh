#!/usr/bin/env bash
# Run this from an Ubuntu terminal with the exercise workspace sourced.
set -eo pipefail
export ROS_DOMAIN_ID=${LAB_DOMAIN_ID:-84}
logs=$(mktemp -d)
echo "Logs: $logs"
setsid ros2 launch mobile_lab room.launch.py slam:=true rviz:=false >"$logs/room.log" 2>&1 &
room=$!
navigator=""
cleanup() {
  if [[ -n "$navigator" ]]; then kill -INT -- "-$navigator" 2>/dev/null || true; fi
  kill -INT -- "-$room" 2>/dev/null || true
  wait || true
}
trap cleanup EXIT
timeout 35 ros2 topic echo /map nav_msgs/msg/OccupancyGrid --once --field info.width >"$logs/map-width"
cat "$logs/map-width"
ros2 topic pub -r 10 -t 45 /cmd_vel geometry_msgs/msg/Twist '{angular: {z: 0.75}}' >"$logs/survey.log"
sleep 2
setsid ros2 run mobile_lab navigator >"$logs/navigation.log" 2>&1 &
navigator=$!
for _ in {1..80}; do
  if grep -q 'Goal reached' "$logs/navigation.log"; then
    cat "$logs/navigation.log"
    if [[ -n "${LAB_MAP_DIR:-}" ]]; then
      mkdir -p "$LAB_MAP_DIR"
      ros2 run nav2_map_server map_saver_cli -f "$LAB_MAP_DIR/room"
    fi
    exit 0
  fi
  if grep -qE 'unreachable|Traceback' "$logs/navigation.log"; then break; fi
  sleep 1
done
cat "$logs/navigation.log"
tail -n 20 "$logs/room.log"
exit 1
