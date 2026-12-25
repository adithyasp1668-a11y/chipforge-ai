from itertools import product


def count_vectors(n):
    q = 0
    for rst, en in [(1, 1), (0, 0), (0, 1), (0, 0)] + [(0, 1)] * (2**n) + [(1, 0)]:
        q = 0 if rst else (q + en) % (2**n)
        yield [rst, en], q, (
            "Reset" if rst else "Hold" if not en else "Increment" if q else "Wrap"
        )


def shifts(n):
    bits = "0" * n
    for i, x in enumerate("0110010110101001110010101101011000"):
        rst, en = int(i in (0, 31)), int(i not in (4, 9, 21))
        if rst:
            bits = "0" * n
        elif en:
            bits = bits[1:] + x
        yield [rst, en, int(x)], int(bits, 2), (
            "Reset" if rst else "Shift" if en else "Hold"
        )


def detector():
    history = ""
    for i, b in enumerate("110101101100101010100010101"):
        rst = int(i in (0, 12))
        history = "" if rst else history + b
        match = history.endswith("101")
        yield [rst, int(b)], int(match), (
            "Reset" if rst else "Detect" if match else "Search"
        )


def queue(n):
    data = []
    ops = (
        ["reset", "pop"]
        + ["push"] * 5
        + ["both", "idle", "pop", "both", "push"]
        + ["pop"] * 5
        + ["both", "push", "push", "reset", "pop"]
        + ["push", "both", "pop"] * 4
    )
    for i, op in enumerate(ops):
        rst = int(op == "reset")
        wr = int(op in ("push", "both"))
        rd = int(op in ("pop", "both"))
        value = (i * 11 + 1) % (2**n)
        label = op.capitalize()
        if rst:
            data.clear()
        else:
            if rd:
                if data:
                    data.pop(0)
                else:
                    label = "Empty read"
            if wr:
                if len(data) < 4:
                    data.append(value)
                else:
                    label = "Full write"
        yield [rst, wr, rd, value], ((len(data) == 4) << (n + 1)) | (
            (not data) << n
        ) | (data[0] if data else 0), label


def register(add):
    for n in (2, 8):
        add(
            f"{n}-bit counter",
            f"{n}-bit up counter. Rising clk, synchronous active-high reset to zero, increment if enabled else hold. Wrap after {2**n-1}.",
            dict(reset=1, enable=1),
            n,
            """always @(posedge clk) begin
    if (reset) q <= 0;
    else if (enable) q <= q + 1'b1;
end""",
            ("if (enable)", "if (!enable)"),
            count_vectors(n),
            True,
        )
    for n in (4, 8, 16):
        add(
            f"{n}-bit shift register",
            f"{n}-bit serial-in parallel-out. At rising clk active-high synchronous reset clears q, otherwise enable shifts left and inserts din at bit 0, else hold.",
            dict(reset=1, enable=1, din=1),
            n,
            f"""always @(posedge clk) begin
    if (reset) q <= 0;
    else if (enable) q <= {{q[{n-2}:0], din}};
end""",
            (", din}", ", ~din}"),
            shifts(n),
            True,
        )
    for n in (2, 3, 4):
        add(
            f"{n}-bit decoder",
            f"Decode {n}-bit sel to a {2**n}-bit one-hot q. Set bit sel when enabled, otherwise zero.",
            dict(enable=1, sel=n),
            2**n,
            f"assign q = enable ? ({2**n}'d1 << sel) : 0;",
            ("<<", ">>"),
            (
                ([e, s], e * (2**s), "Select" if e else "Disabled")
                for e, s in product(range(2), range(2**n))
            ),
        )
    for n in (4, 8):
        terms = "\n           ".join(
            f"data[{i}] ? {n.bit_length()}'d{n+i} :" for i in reversed(range(n))
        )
        add(
            f"{n}-bit priority encoder",
            f"Encode highest asserted bit of {n}-bit data. q packs valid above the binary index. Zero input produces zero.",
            dict(data=n),
            n.bit_length(),
            "assign q = " + terms + " 0;",
            ("data[0]", "1'b0"),
            (
                ([x], n + x.bit_length() - 1 if x else 0, "Priority" if x else "Idle")
                for x in range(2**n)
            ),
        )
    add(
        "101 detector FSM",
        "Moore FSM for overlapping 101 on serial din. Rising clk, synchronous active-high reset to idle. q high after sampling the final 1 for one cycle.",
        dict(reset=1, din=1),
        1,
        """localparam IDLE=0, ONE=1, TEN=2, HIT=3;
reg [1:0] state;
always @(posedge clk) begin
    if (reset) state <= IDLE;
    else case (state)
        IDLE: state <= din ? ONE : IDLE;
        ONE:  state <= din ? ONE : TEN;
        TEN:  state <= din ? HIT : IDLE;
        HIT:  state <= din ? ONE : TEN;
    endcase
end
always @* q = (state == HIT);""",
        ("HIT:  state <= din ? ONE : TEN", "HIT:  state <= IDLE"),
        detector(),
        True,
    )
    for n in (4, 8):
        add(
            f"{n}-bit FIFO",
            f"Depth 4, {n}-bit first-word-visible FIFO. Rising clk, synchronous active-high reset empties. Pop rd before push wr of din. Ignore underflow and overflow. q packs full, empty, head MSB to LSB. Empty head is zero.",
            dict(reset=1, wr=1, rd=1, din=n),
            n + 2,
            f"""reg [{4*n-1}:0] buffer_q;
reg [2:0] used;
wire pop = rd && used != 0;
wire push = wr && (used < 4 || pop);
always @(posedge clk) begin
    if (reset) begin
        used <= 0;
        buffer_q <= 0;
    end else begin
        used <= used + push - pop;
        if (pop) buffer_q <= buffer_q >> {n};
        if (push) buffer_q[(used-pop)*{n} +: {n}] <= din;
    end
end
always @* q = {{used == 4, used == 0, used == 0 ? {n}'d0 : buffer_q[{n-1}:0]}};""",
            ("used < 4 || pop", "used < 4"),
            queue(n),
            True,
        )
