// Research: for each address (hex): "d:ADDR" decompiles the function there,
// "r:ADDR" lists references to it (code and words in memory that hold it).
// Use "x" instead of "=" in arguments: .bat files split at "=".
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.Reference;

public class Look extends GhidraScript {
    @Override
    public void run() throws Exception {
        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);
        println("functions: " + currentProgram.getFunctionManager().getFunctionCount());
        for (String arg : getScriptArgs()) {
            Address a = toAddr(Long.parseLong(arg.substring(2), 16));
            StringBuilder out = new StringBuilder("\n#### " + arg + "\n");
            if (arg.startsWith("r:")) {
                for (Reference r : getReferencesTo(a)) {
                    Function f = getFunctionContaining(r.getFromAddress());
                    out.append(r.getFromAddress() + " " + r.getReferenceType() + " in "
                        + (f == null ? "-" : f.getEntryPoint()) + "\n");
                }
                byte[] want = new byte[4];
                long v = a.getOffset();
                for (int i = 0; i < 4; i++) want[i] = (byte) (v >> (8 * i));
                Address at = currentProgram.getMinAddress();
                int n = 0;
                while (n < 40 && (at = find(at, want)) != null) {
                    Function f = getFunctionContaining(at);
                    out.append("word at " + at + " in " + (f == null ? "-" : f.getEntryPoint()) + "\n");
                    at = at.add(1);
                    n++;
                }
            } else {
                Function f = getFunctionContaining(a);
                if (f == null) {
                    disassemble(a);
                    f = createFunction(a, null);
                }
                if (f == null) {
                    out.append("no function\n");
                } else {
                    DecompileResults r = decomp.decompileFunction(f, 60, monitor);
                    out.append(r.getDecompiledFunction() == null ? "failed" : r.getDecompiledFunction().getC());
                }
            }
            println(out.toString());
        }
    }
}
