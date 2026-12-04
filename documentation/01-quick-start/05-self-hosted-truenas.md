---
icon: server
title: TrueNAS
---

# Self-hosting on TrueNAS

speicher.md is available as an app in the TrueNAS app catalog.

## 1. Install the app

In TrueNAS, open **Apps**, search for **speicher.md** and click **Install**.

If you store the data in host paths instead of ixVolumes, the containers need access to these directories:

- The speicher container runs as the user `apps` (UID 568). Give this user read and write permissions on the Data Storage.
- The Postgres container runs as the user `netdata` (UID 999). Give this user read and write permissions on the Postgres Data Storage.

If you want to make speicher.md available outside your own network, set the **Public URL** field to your domain, for example `https://docs.example.com`. Without a public domain you cannot share content with people outside your network and receive webhooks from GitHub. Without webhooks, speicher.md updates repositories from GitHub every 15 minutes instead of right after a push.

## 2. Set up HTTPS

speicher.md serves plain HTTP. To serve it over HTTPS under your own domain, you need to configure a reverse proxy in front of it:

1. Move the TrueNAS web interface to other ports under **System → General Settings → GUI**, so that ports 80 and 443 are free for the proxy.
2. Install a reverse proxy, such as nginx or Caddy. Nginx Proxy Manager is available in the TrueNAS app catalog. Caddy can be installed as a custom app.
3. In the proxy, forward your domain to the port of the speicher.md app (In TrueNAS this is the port 30640 by default).
4. Set the **Public URL** of the speicher.md app to your domain, for example `https://docs.example.com`.

For the headers the proxy must send, see [Other proxies](../05-operations/04-reverse-proxy-and-tls.md#other-proxies).

## 3. Claim the instance

Open the speicher.md app in your browser via the Web UI Button. The claim page will show you a code, such as `DEFTIG-KNOEDL-4015`.

To approve it, open **Apps → speicher.md** in TrueNAS. Under **Workloads**, open the shell of the **speicher** container and run this command with your code:

```sh
speicher claim <YOUR-CODE>
```

Within a few seconds, the browser will open the setup page.

:::note
The claimed browser is a temporary administrator. It can configure the instance until you [become the first administrator](02-setup-instance.md#4-become-the-first-administrator). After that, the instance can no longer be claimed.
:::

**[Continue with setting up the instance →](02-setup-instance.md)**
