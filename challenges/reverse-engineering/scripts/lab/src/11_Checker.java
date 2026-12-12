// Java crackme: compiled to bytecode in checker.jar. javap (JDK) or a decompiler (jadx, CFR, JD-GUI) reads it.
public class Checker {
    private static final int[] DATA = { @ENC@ };

    static boolean check(String s) {
        if (s.length() != DATA.length) return false;
        for (int i = 0; i < DATA.length; i++) {
            if (((s.charAt(i) * 3 + i) ^ 0x55) != DATA[i]) return false;
        }
        return true;
    }

    public static void main(String[] args) {
        String in = args.length > 0 ? args[0] : "";
        System.out.println(check(in) ? "Correct!" : "Nope.");
    }
}
