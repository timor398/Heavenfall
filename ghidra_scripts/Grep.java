// Research: decompile every function between two addresses and list those
// whose C contains all the given words. Arguments: START END WORD...
// (hex addresses; words as written in the decompiled C, e.g. "0xd4)" "0x34").
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;

public class Grep extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        Address start = toAddr(Long.parseLong(args[0], 16));
        Address end = toAddr(Long.parseLong(args[1], 16));
        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);
        for (Function f : currentProgram.getFunctionManager().getFunctions(start, true)) {
            if (f.getEntryPoint().compareTo(end) > 0) break;
            DecompileResults r = decomp.decompileFunction(f, 30, monitor);
            if (r.getDecompiledFunction() == null) continue;
            String c = r.getDecompiledFunction().getC();
            boolean all = true;
            for (int i = 2; i < args.length; i++) all &= c.contains(args[i]);
            if (all) println("MATCH " + f.getEntryPoint() + " " + c.length());
        }
    }
}
