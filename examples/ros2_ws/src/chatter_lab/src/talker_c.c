#define _POSIX_C_SOURCE 200809L
#include <stdbool.h>
#include <signal.h>
#include <stdio.h>
#include <time.h>

#include <rcl/error_handling.h>
#include <rcl/rcl.h>
#include <rosidl_runtime_c/string_functions.h>
#include <std_msgs/msg/detail/string__functions.h>
#include <std_msgs/msg/string.h>
#include <std_msgs/msg/detail/string__type_support.h>

static volatile sig_atomic_t running = 1;

static void stop(int signal_number)
{
  (void)signal_number;
  running = 0;
}

int main(int argc, char **argv)
{
  signal(SIGINT, stop);
  signal(SIGTERM, stop);
  rcl_allocator_t allocator = rcl_get_default_allocator();
  rcl_init_options_t options = rcl_get_zero_initialized_init_options();
  rcl_context_t context = rcl_get_zero_initialized_context();
  rcl_node_t node = rcl_get_zero_initialized_node();
  rcl_node_options_t node_options = rcl_node_get_default_options();
  rcl_publisher_t endpoint = rcl_get_zero_initialized_publisher();
  rcl_publisher_options_t endpoint_options = rcl_publisher_get_default_options();
  std_msgs__msg__String message;
  bool context_ready = false, node_ready = false, endpoint_ready = false;
  bool message_ready = false;
  int status = 1;
  if (rcl_init_options_init(&options, allocator) != RCL_RET_OK) {
    fprintf(stderr, "Could not initialize ROS options\n");
    return 1;
  }
  if (rcl_init(argc, (const char * const *)argv, &options, &context) != RCL_RET_OK) {
    goto cleanup;
  }
  context_ready = true;
  if (rcl_node_init(&node, "lab_talker_c", "", &context, &node_options) != RCL_RET_OK) {
    goto cleanup;
  }
  node_ready = true;
  // Use the same message type and topic as the C++ examples.
  if (rcl_publisher_init(&endpoint, &node,
      ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, String),
      "lab_chatter", &endpoint_options) != RCL_RET_OK) {
    goto cleanup;
  }
  endpoint_ready = true;
  if (!std_msgs__msg__String__init(&message)) {
    goto cleanup;
  }
  message_ready = true;
  unsigned long count = 0;
  while (running) {
    char text[96];
    snprintf(text, sizeof(text), "Hello from C: %lu", count++);
    if (!rosidl_runtime_c__String__assign(&message.data, text) ||
        rcl_publish(&endpoint, &message, NULL) != RCL_RET_OK) {
      goto cleanup;
    }
    printf("Sent: %s\n", message.data.data);
    fflush(stdout);
    nanosleep(&(struct timespec){.tv_sec = 1}, NULL);
  }
  status = 0;

cleanup:
  if (status) {
    fprintf(stderr, "ROS C node failed: %s\n", rcl_get_error_string().str);
  }
  if (message_ready) {
    std_msgs__msg__String__fini(&message);
  }
  if (endpoint_ready && rcl_publisher_fini(&endpoint, &node) != RCL_RET_OK) {
    status = 1;
  }
  if (node_ready && rcl_node_fini(&node) != RCL_RET_OK) {
    status = 1;
  }
  if (context_ready) {
    if (rcl_shutdown(&context) != RCL_RET_OK) {
      status = 1;
    }
    if (rcl_context_fini(&context) != RCL_RET_OK) {
      status = 1;
    }
  }
  if (rcl_init_options_fini(&options) != RCL_RET_OK) {
    status = 1;
  }
  return status;
}
