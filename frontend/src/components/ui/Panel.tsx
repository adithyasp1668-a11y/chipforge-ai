export default function Panel({ title, children, close }: any) {
  return (
    <div className="shade">
      <section role="dialog">
        <div className="row">
          <h2>{title}</h2>
          <button className="right" onClick={close}>
            Close
          </button>
        </div>
        {children}
      </section>
    </div>
  );
}
