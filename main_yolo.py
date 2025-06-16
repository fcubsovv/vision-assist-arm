from state_control import StateControl
import cv2


def main():
    print("Starting controller...")
    controller = StateControl()

    try:
        while True:  # Simple infinite loop
            # 1. Execute current state
            controller.execute_state()

            # 2. Check for quit key (optional)
            if cv2.waitKey(1) == ord("q"):
                break

    except KeyboardInterrupt:
        print("\nShutting down gracefully...")
    finally:
        cv2.destroyAllWindows()
        print("System shutdown complete")


if __name__ == "__main__":
    main()
