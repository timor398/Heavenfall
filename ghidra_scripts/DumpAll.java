// Research: decompiles every function into one text file, in address order,
// each after a line "#### ADDRESS". Arguments: OUTPUT_FILE THREADS
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

public class DumpAll extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        int threads = Integer.parseInt(args[1]);
        List<Function> functions = new ArrayList<>();
        for (Function f : currentProgram.getFunctionManager().getFunctions(true)) functions.add(f);
        String[] found = new String[functions.size()];
        AtomicInteger next = new AtomicInteger();
        ExecutorService pool = Executors.newFixedThreadPool(threads);
        for (int t = 0; t < threads; t++) {
            pool.submit(() -> {
                DecompInterface decomp = new DecompInterface();
                decomp.openProgram(currentProgram);
                for (int i = next.getAndIncrement(); i < found.length; i = next.getAndIncrement()) {
                    DecompileResults r = decomp.decompileFunction(functions.get(i), 30, monitor);
                    found[i] = r.getDecompiledFunction() == null
                        ? "\nfailed: " + r.getErrorMessage() + "\n" : r.getDecompiledFunction().getC();
                }
                decomp.dispose();
            });
        }
        pool.shutdown();
        pool.awaitTermination(1, TimeUnit.HOURS);
        int failed = 0;
        try (PrintWriter out = new PrintWriter(args[0], "UTF-8")) {
            for (int i = 0; i < found.length; i++) {
                if (found[i] == null || found[i].startsWith("\nfailed")) failed++;
                out.print("#### " + functions.get(i).getEntryPoint() + "\n" + found[i] + "\n");
            }
        }
        println("#### dumped " + found.length + " functions, failed " + failed);
    }
}
