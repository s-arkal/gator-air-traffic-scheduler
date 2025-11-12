import sys

from scheduler import Scheduler


def main():
    """
    Main function to run the scheduler.
    """

    # Warning for incorrect usage
    if len(sys.argv) != 2:
        print("Usage: python3 gatorAirTrafficScheduler.py <input_filename>")
        return

    # Extract input and output filenames
    input_filename = sys.argv[1]
    output_filename = input_filename.replace(".txt", "") + "_output_file.txt"

    try:
        with (
            open(input_filename, "r") as input_file,
            open(output_filename, "w") as output_file,
        ):
            # Initialize Scheduler
            scheduler = Scheduler(output_file)

            # Parse through input file for commands
            for line in input_file:
                line = line.strip()
                if not line:
                    continue

                try:
                    # Parse through each command line and arguments
                    command, args_str = line.split("(", 1)
                    args_str = args_str.rsplit(")", 1)[0]

                    if args_str:
                        args = [int(arg.strip()) for arg in args_str.split(",")]
                    else:
                        args = []

                    if command == "Initialize" and len(args) == 1:
                        scheduler.op_initialize(*args)

                    elif command == "SubmitFlight" and len(args) == 5:
                        scheduler.op_submit_flight(*args)

                    elif command == "CancelFlight" and len(args) == 2:
                        scheduler.op_cancel_flight(*args)

                    elif command == "Reprioritize" and len(args) == 3:
                        scheduler.op_reprioritize(*args)

                    elif command == "AddRunways" and len(args) == 2:
                        scheduler.op_add_runways(*args)

                    elif command == "GroundHold" and len(args) == 3:
                        scheduler.op_ground_hold(*args)

                    elif command == "PrintActive" and len(args) == 0:
                        scheduler.op_print_active()

                    elif command == "PrintSchedule" and len(args) == 2:
                        scheduler.op_print_schedule(*args)

                    elif command == "Tick" and len(args) == 1:
                        scheduler.op_tick(*args)

                    elif command == "Quit" and len(args) == 0:
                        scheduler.op_quit()
                        break

                    else:
                        output_file.write(f"Invalid command or arguments: {line}\n")

                except Exception as e:
                    output_file.write(f"Error processing command: {line} -> {e}\n")

    except FileNotFoundError:
        print(f"Error: Input file '{input_filename}' not found.")
    except Exception as e:
        print(f"An unexpected application error occurred: {e}")


if __name__ == "__main__":
    main()
