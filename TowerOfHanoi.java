/**
 * Tower of Hanoi - Classic Recursive Algorithm
 *
 * The Tower of Hanoi is a mathematical puzzle consisting of three rods and a number of disks
 * of different sizes which can slide onto any rod. The puzzle starts with the disks stacked
 * on one rod in ascending order of size, smallest at the top.
 *
 * The objective is to move the entire stack to another rod, following these rules:
 * 1. Only one disk can be moved at a time
 * 2. Each move consists of taking the upper disk from one stack and placing it on another
 * 3. No disk may be placed on top of a smaller disk
 */
public class TowerOfHanoi {

    // Counter to track the number of moves
    private static int moveCount = 0;

    /**
     * Solves the Tower of Hanoi puzzle recursively
     *
     * @param n Number of disks
     * @param source Source rod
     * @param destination Destination rod
     * @param auxiliary Auxiliary rod (helper)
     */
    public static void solveHanoi(int n, char source, char destination, char auxiliary) {
        if (n == 1) {
            moveCount++;
            System.out.println("Move " + moveCount + ": Move disk 1 from rod " + source + " to rod " + destination);
            return;
        }

        // Move n-1 disks from source to auxiliary using destination as helper
        solveHanoi(n - 1, source, auxiliary, destination);

        // Move the nth disk from source to destination
        moveCount++;
        System.out.println("Move " + moveCount + ": Move disk " + n + " from rod " + source + " to rod " + destination);

        // Move n-1 disks from auxiliary to destination using source as helper
        solveHanoi(n - 1, auxiliary, destination, source);
    }

    /**
     * Calculates the minimum number of moves required
     * Formula: 2^n - 1
     *
     * @param n Number of disks
     * @return Minimum number of moves
     */
    public static int calculateMinMoves(int n) {
        return (int) Math.pow(2, n) - 1;
    }

    /**
     * Main method to demonstrate the Tower of Hanoi solution
     */
    public static void main(String[] args) {
        int numberOfDisks = 3; // You can change this value

        System.out.println("========================================");
        System.out.println("Tower of Hanoi - Recursive Solution");
        System.out.println("========================================");
        System.out.println("Number of disks: " + numberOfDisks);
        System.out.println("Minimum moves required: " + calculateMinMoves(numberOfDisks));
        System.out.println("========================================\n");

        // Reset move counter
        moveCount = 0;

        // Solve the puzzle
        // Convention: A = source, C = destination, B = auxiliary
        solveHanoi(numberOfDisks, 'A', 'C', 'B');

        System.out.println("\n========================================");
        System.out.println("Puzzle solved in " + moveCount + " moves!");
        System.out.println("========================================");

        // Demonstrate with different number of disks
        System.out.println("\n\n--- Example with 4 disks ---\n");
        numberOfDisks = 4;
        System.out.println("Number of disks: " + numberOfDisks);
        System.out.println("Minimum moves required: " + calculateMinMoves(numberOfDisks));
        System.out.println();

        moveCount = 0;
        solveHanoi(numberOfDisks, 'A', 'C', 'B');

        System.out.println("\nPuzzle solved in " + moveCount + " moves!");
    }
}
