import React from "react";

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { error: null, info: null };
  }

  componentDidCatch(error, info) {
    this.setState({ error, info });
    // also log
    console.error("ErrorBoundary caught:", error, info);
  }

  render() {
    if (this.state.error) {
      return (
        <div style={{ padding: 24, color: "#b91c1c", background: "#fff7f7" }}>
          <h2>Application error</h2>
          <pre style={{ whiteSpace: "pre-wrap" }}>{String(this.state.error)}</pre>
          {this.state.info && <details style={{ whiteSpace: "pre-wrap" }}>{this.state.info.componentStack}</details>}
        </div>
      );
    }
    return this.props.children;
  }
}
