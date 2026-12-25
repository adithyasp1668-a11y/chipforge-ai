export default function Versions({ items, open }: any) {
  return (
    <div className="cards">
      {items.map((v, i) => (
        <section key={i}>
          <small>{v.created || v.date}</small>
          <h3>{v.title || v.name}</h3>
          <p>
            {v.decision
              ? v.decision + " · " + v.passed + "/" + v.total + " passed"
              : v.name}
          </p>
          <button onClick={() => open(v)}>Open design →</button>
        </section>
      ))}
    </div>
  );
}
