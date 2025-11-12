import subprocess
import time

def main():
    # Ask user how many times to run
    try:
        num_runs = int(input("Enter how many times to run the program: "))
        if num_runs <= 0:
            print("Number of runs must be greater than zero.")
            return
    except ValueError:
        print("Invalid input. Please enter an integer.")
        return

    command = ["python3", "gatorAirTrafficScheduler.py", "test1.txt"]
    total_time = 0

    print(f"\nRunning '{' '.join(command)}' {num_runs} times...\n")

    for i in range(1, num_runs + 1):
        start = time.time()
        subprocess.run(command)
        end = time.time()
        elapsed = end - start
        total_time += elapsed
        print(f"Run {i}: {elapsed:.3f} seconds")

    avg_time = total_time / num_runs
    print("\n--- Summary ---")
    print(f"Total time: {total_time:.3f} seconds")
    print(f"Average time per run: {avg_time:.3f} seconds")

if __name__ == "__main__":
    main()
