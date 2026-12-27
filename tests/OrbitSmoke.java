// OWL state harness adapted from Bauliere's Meimei-widget (MIT).
// Copyright (c) 2026 Bauliere. See LICENSE.
import dev.omalauncher.widgets.lang.*;
import dev.omalauncher.widgets.lang.Compiler;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

/** Runs the compiled widget's frame actions and UI expressions without Android or networking. */
public final class OrbitSmoke implements Host {
    private static final Json JSON = Json.INSTANCE;
    private static final Value NONE = Null.INSTANCE;
    private static final List<String> WATCH = List.of(
        "dayKey", "id", "bodyName", "pinned", "picked", "arrival", "angle", "pitch", "held", "spin",
        "allowed", "phase", "sky", "mixSkies", "mySkies", "kind", "globe");
    private final Program program;
    private final Env root = Env.Companion.root(this);
    private final Budget budget = System.getProperty("orbit.steps") == null
        ? new Budget() : new Budget(Integer.getInteger("orbit.steps"), 1_000_000_000L);
    private final List<Value> calls = new ArrayList<>();
    private final List<Value> texts = new ArrayList<>();
    private final List<Tap> taps = new ArrayList<>();
    private final Map<String,Tap> gestures = new HashMap<>();
    private record Tap(Action action, Env scope) {}
    private final Map<String,Integer> slots = new HashMap<>();
    private final Map<Integer,Value> cells = new HashMap<>();
    private final Set<Integer> derived = new HashSet<>();
    private double seconds;

    private static Value number(double v) { return JSON.parse(Double.toString(v)); }
    private static Value token(String name) { return JSON.parse("\"" + name + "\""); }
    private int slot(String name) {
        Integer index = slots.get(name);
        if (index == null) throw new AssertionError("Missing global: " + name);
        return index;
    }
    private Global global(String name) { return program.getGlobals().get(slot(name)); }

    OrbitSmoke(Program program) {
        this.program = program;
        int i = 0;
        for (Global g : program.getGlobals()) {
            slots.put(g.getName(), i);
            if (g instanceof Global.Let) derived.add(i);
            if (g instanceof Global.Asset) cells.put(i, token("asset:" + g.getName()));
            i++;
        }
        if (!(global("now") instanceof Global.Source now)
            || !"clock".equals(now.getKind()) || now.getEvery() != 15)
            throw new AssertionError("Expected source now = clock every 15s");
        if (program.getTriggers().stream().noneMatch(t -> t.getKind() == TriggerKind.FRAME))
            throw new AssertionError("Expected an every frame action");
        for (String name : WATCH) slot(name);
        for (String name : List.of("pinned", "picked", "mySkies", "mixSkies")) {
            if (!(global(name) instanceof Global.State s) || !s.getPersist())
                throw new AssertionError("Expected persistent state: " + name);
        }
    }

    private void invalidate() { cells.keySet().removeIf(derived::contains); }
    public Value read(int index) {
        if (cells.containsKey(index)) return cells.get(index);
        if (!(program.getGlobals().get(index) instanceof Global.Let let)) return NONE;
        Value value = let.getValue().invoke(root);
        cells.put(index, value);
        return value;
    }
    public void write(int index, Value value) {
        if (!Objects.equals(cells.put(index, value), value)) invalidate();
    }
    public Integer theme(String name) { return 0xffb4cbff; }
    public double time() { return seconds; }
    public Budget getBudget() { return budget; }
    public void report(String error) { throw new AssertionError(error); }
    public void act(String method, List<? extends Value> args) {
        calls.add(new Obj(Map.of("method", token(method), "args", new Lst(args))));
    }
    public Value tile(String key) {
        return switch (key) {
            case "tileWidth", "tileHeight" -> number(260);
            case "screenWidth" -> number(360);
            case "screenHeight" -> number(800);
            case "cols", "rows" -> number(3);
            default -> NONE;
        };
    }

    // Test the compiled expressions and scopes, not the physical Android layout.
    // Consume a single OWL instruction budget for the entire visible tree, even scroll content.
    private void visit(List<WNode> nodes, Env env, int width, int height) {
        if (nodes == null) return;
        for (WNode node : nodes) {
            if (node instanceof WNode.If branch) {
                visit(branch.getCond().invoke(env).getTruthy() ? branch.getThen() : branch.getOrElse(),
                    env, width, height);
            } else if (node instanceof WNode.Lets lets) {
                visit(lets.getChildren(), env.lets(lets.getValues()), width, height);
            } else if (node instanceof WNode.Use use) {
                for (Ev v : use.getWrapper().values()) v.invoke(env);
                Value[] args = use.getArgs().stream().map(v -> v.invoke(env)).toArray(Value[]::new);
                visit(use.getBody(), root.child(args), width, height);
            } else if (node instanceof WNode.For loop) {
                int pos = 0;
                for (Value item : Builtins.INSTANCE.iterable(loop.getList().invoke(env))) {
                    Env scope = env.child(item, number(pos++));
                    if (loop.getKey() != null) loop.getKey().invoke(scope);
                    visit(loop.getBody(), scope, width, height);
                }
            } else if (node instanceof WNode.Element element) {
                Map<String,Value> props = new HashMap<>();
                element.getProps().forEach((k,v) -> props.put(k, v.invoke(env)));
                if (props.containsKey("visible") && !props.get("visible").getTruthy()) continue;
                for (Ev v : element.getAnimations().values()) v.invoke(env);
                if (element.getKind().equals("Text")) texts.add(props.get("text"));
                if (element.getKind().equals("Image") && props.get("src") == NONE)
                    throw new AssertionError("Missing image asset");
                for (String key : List.of("onDrag","onDragEnd")) {
                    Action h = element.getHandlers().get(key);
                    if(h!=null)gestures.put(key,new Tap(h,env));
                }
                Action tap = element.getHandlers().get("onTap");
                if (tap != null) taps.add(new Tap(tap, env));
                Env scope = element.getKind().equals("Canvas")
                    ? env.child(number(width), number(height)) : env;
                visit(element.getChildren(), scope, width, height);
            } else if (node instanceof WNode.Draw draw) {
                for (Ev v : draw.getArgs()) v.invoke(env);
                for (Ev v : draw.getNamed().values()) v.invoke(env);
                visit(draw.getChildren(), env, width, height);
            } else throw new AssertionError("Unsupported node: " + node);
        }
    }

    private void render(boolean screen, Value tap) {
        taps.clear(); gestures.clear();
        texts.clear();
        invalidate();
        budget.run(() -> {
            if (program.getFps() != null) program.getFps().invoke(root);
            if (screen && program.getScreenTitle() != null) program.getScreenTitle().invoke(root);
            visit(screen ? program.getScreen() : program.getRoot(), root,
                screen ? 360 : 260, screen ? 800 : 260);
            return null;
        });
        if (tap != null) {
            Tap target = taps.get(ValueKt.num(tap).intValue());
            List<Value> params = target.action.getParams().stream().map(k -> number(0)).toList();
            budget.run(() -> target.action.getRun().invoke(target.scope, params));
        }
    }

    // Restart with only persisted state, or simulate an empty installation.
    private void restart(boolean fresh) {
        seconds = 0;
        for (int i=0; i<program.getGlobals().size(); i++) {
            if (program.getGlobals().get(i) instanceof Global.State s
                && (fresh || !s.getPersist())) cells.remove(i);
        }
        invalidate();
        for (int i=0; i<program.getGlobals().size(); i++) {
            if (program.getGlobals().get(i) instanceof Global.State s && !cells.containsKey(i))
                write(i, budget.eval(s.getInit(), root));
        }
    }
    private Obj step(Map<String,Value> request) {
        calls.clear();
        boolean first = !cells.containsKey(slot("now"));
        write(slot("now"), Objects.requireNonNull(request.get("now")));
        if (slots.containsKey("modes")) write(slot("modes"), JSON.parse("{\"saver\":false}"));
        if (request.get("sources") instanceof Obj sources) {
            sources.getFields().forEach((k,v) -> {
                if (!(global(k) instanceof Global.Source)) throw new AssertionError("Not source: " + k);
                write(slot(k), v);
            });
        }
        boolean fresh = request.getOrDefault("fresh", NONE).getTruthy();
        if (first || fresh || request.getOrDefault("restart", NONE).getTruthy()) restart(fresh);
        if (request.get("set") instanceof Obj patch) {
            patch.getFields().forEach((k,v) -> {
                if (!(global(k) instanceof Global.State)) throw new AssertionError("Not state: " + k);
                write(slot(k), v);
            });
        }
        int frames = ValueKt.num(request.getOrDefault("frames", number(1))).intValue();
        Value dt = request.getOrDefault("dt", number(0.1));
        for (int i=0; i<frames; i++) {
            seconds += ValueKt.num(dt);
            invalidate();
            for (Trigger t : program.getTriggers()) {
                if (t.getKind() != TriggerKind.FRAME) continue;
                Action a = t.getAction();
                List<Value> args = a.getParams().stream()
                    .map(k -> k.equals("dt") ? dt : number(0)).toList();
                budget.run(() -> a.getRun().invoke(root, args));
            }
        }
        Map<String,Value> watch = new LinkedHashMap<>();
        if (request.containsKey("render")) {
            render(ValueKt.text(request.get("render")).equals("screen"), request.get("tap"));
            watch.put("texts", new Lst(texts));
            watch.put("calls", new Lst(calls));
            if(request.containsKey("gesture")) {
                Tap target=gestures.get(ValueKt.text(request.get("gesture")));
                List<Value> params=target.action.getParams().stream().map(k->request.getOrDefault(k, number(0))).toList();
                budget.run(()->target.action.getRun().invoke(target.scope,params));
                invalidate();
            }
            watch.put("taps", number(taps.size()));
            for (String name : List.of("panel", "tempLabel", "timeLabel", "dateLabel"))
                watch.put(name, budget.run(() -> read(slot(name))));
        } else if (!calls.isEmpty()) throw new AssertionError("Unexpected host action on frame");
        for (String name : WATCH) watch.put(name, budget.run(() -> read(slot(name))));
        return new Obj(watch);
    }

    public static void main(String[] args) throws IOException {
        if (args.length != 2) throw new IllegalArgumentException("Expected widget.owl and language");
        Program p = Compiler.Companion.compile(Files.readString(Path.of(args[0])), args[1]);
        for (String warning : p.getWarnings()) System.err.println(warning);
        OrbitSmoke host = new OrbitSmoke(p);
        var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        var output = new PrintWriter(new OutputStreamWriter(System.out, StandardCharsets.UTF_8), true);
        String line;
        int row = 0;
        while ((line = input.readLine()) != null) {
            row++;
            Obj request = (Obj) JSON.parse(line);
            try {
                Obj state = host.step(request.getFields());
                output.println(Objects.requireNonNull(JSON.write(state, 65536)));
            } catch (RuntimeException | AssertionError err) {
                throw new AssertionError("Request " + row + " failed: "
                    + line.substring(0, Math.min(line.length(), 220)), err);
            }
        }
    }
}
