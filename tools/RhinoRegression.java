// Run the installed Rhino interpreter without starting Forge or touching a save.
// java -cp "<rhino-jar>;<gson-jar>" tools/RhinoRegression.java <scripts> [--next <scripts>]
import dev.latvian.mods.rhino.Context;
import java.nio.file.Files;
import java.nio.file.Path;

class RhinoRegression {
    public static void main(String[] args) throws Exception {
        if (args.length == 0) throw new IllegalArgumentException("Expected one or more scripts");
        var context = Context.enter();
        var scope = context.initSafeStandardObjects();
        Object result = null;
        for (int i = 0; i <= args.length; i++) {
            if (i == args.length || "--next".equals(args[i])) {
                if (!"PASS".equals(result)) throw new AssertionError("Expected PASS, got " + result);
                System.out.println("PASS: " + Path.of(args[i - 1]).getFileName());
                scope = context.initSafeStandardObjects();
                result = null;
                continue;
            }
            result = context.evaluateString(scope, Files.readString(Path.of(args[i])), args[i], 1, null);
        }
    }
}
