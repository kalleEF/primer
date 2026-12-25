/** A small client for the W3C WebDriver protocol. It needs nothing but Node. */

const ELEMENT = "element-6066-11e4-a52e-4f735466cecf";

const KEYS = {
  Enter: "\uE007",
  Escape: "\uE00C",
  Tab: "\uE004",
  ArrowUp: "\uE013",
  ArrowDown: "\uE015",
};

export class Browser {
  /** @param {string} address Address of the driver. */
  constructor(address) {
    this.address = address;
    this.session = null;
  }

  async request(method, path, body) {
    const response = await fetch(`${this.address}${path}`, {
      method,
      body: body === undefined ? undefined : JSON.stringify(body),
      headers: { "content-type": "application/json" },
    });
    const { value } = await response.json();
    if (!response.ok) throw new Error(`${value?.error}: ${value?.message}`);
    return value;
  }

  /** @param {object} wishes Capabilities that lead to the window of the program. */
  async open(wishes) {
    const value = await this.request("POST", "/session", {
      capabilities: { alwaysMatch: wishes },
    });
    this.session = value.sessionId;
  }

  async close() {
    if (this.session) await this.command("DELETE", "");
    this.session = null;
  }

  command(method, path, body) {
    return this.request(method, `/session/${this.session}${path}`, body);
  }

  /** Runs a function in the page and returns its result. */
  run(script, ...args) {
    return this.command("POST", "/execute/sync", {
      script: `return (${script}).apply(null, arguments)`,
      args,
    });
  }

  /** Runs an asynchronous function in the page and returns its result. */
  runAsync(script, ...args) {
    return this.command("POST", "/execute/async", {
      script: `const done = arguments[arguments.length - 1]; (${script}).apply(null, [...arguments].slice(0, -1)).then(done, (error) => done(String(error)))`,
      args,
    });
  }

  /** Repeats a check in the page until it returns something true. */
  async until(description, script, ...args) {
    const end = Date.now() + 15000;
    let last;
    while (Date.now() < end) {
      try {
        last = await this.run(script, ...args);
        if (last) return last;
      } catch (error) {
        last = error;
      }
      await new Promise((resolve) => setTimeout(resolve, 60));
    }
    const text = await this.run(() => {
      const all = document.body.innerText;
      return all.length > 3000 ? `${all.slice(0, 1500)}\n[…]\n${all.slice(-1500)}` : all;
    }).catch(() => "(no page)");
    throw new Error(`Waited too long for: ${description}. Last result: ${last}\nPage:\n${text}`);
  }

  /** Waits until a visible element contains a text. */
  sees(text, selector = "body") {
    return this.until(
      `"${text}" in ${selector}`,
      (text, selector) =>
        [...document.querySelectorAll(selector)].some((element) => element.innerText?.includes(text)),
      text,
      selector,
    );
  }

  /** The content of a field, as soon as the page shows the field. */
  async value(selector) {
    const field = await this.until(
      `the field ${selector}`,
      (selector) => {
        const field = document.querySelector(selector);
        return field && { value: field.value };
      },
      selector,
    );
    return field.value;
  }

  /** Finds the first visible element with a selector and, if given, a text. */
  async find(selector, text) {
    const element = await this.until(
      `${selector}${text ? ` with "${text}"` : ""}`,
      (selector, text) =>
        [...document.querySelectorAll(selector)].find(
          (element) => element.checkVisibility() && (!text || element.innerText.trim().startsWith(text)),
        ) ?? null,
      selector,
      text ?? null,
    );
    return element[ELEMENT];
  }

  /** Clicks an element. If the page draws it again in this moment, the new one is clicked. */
  async click(selector, text) {
    for (let attempt = 1; ; attempt += 1) {
      const id = await this.find(selector, text);
      try {
        await this.run((element) => element.scrollIntoView({ block: "center" }), { [ELEMENT]: id });
        await this.command("POST", `/element/${id}/click`, {});
        return;
      } catch (error) {
        if (attempt === 5 || !String(error).includes("stale element reference")) throw error;
      }
    }
  }

  /** Replaces the content of a field. */
  async type(selector, text) {
    const id = await this.find(selector);
    await this.command("POST", `/element/${id}/clear`, {});
    await this.command("POST", `/element/${id}/value`, { text: text.replaceAll("\n", KEYS.Enter) });
  }

  /** Presses keys one after another without choosing an element first. */
  async press(...keys) {
    const actions = keys.flatMap((key) => {
      const value = KEYS[key] ?? key;
      return [
        { type: "keyDown", value },
        { type: "keyUp", value },
      ];
    });
    await this.command("POST", "/actions", {
      actions: [{ type: "key", id: "keyboard", actions }],
    });
  }

  async screenshot() {
    return Buffer.from(await this.command("GET", "/screenshot"), "base64");
  }
}
