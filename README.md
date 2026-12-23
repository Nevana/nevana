<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <img src="assets/hero-light.svg" width="900" alt="Tim Harpe, built from blocks on an isometric address map. One free range is marked: you are here, 10.0.10.0/24.">
  </picture>
</p>

<h3 align="center">I build tools for cloud networks, Kubernetes and infrastructure as code.<br>And one app that settles what's for lunch.</h3>

<p align="center">
  <a href="https://cloudipam.dev">cloudipam.dev</a> ·
  <a href="https://demo.cloudipam.dev">Live demo</a> ·
  <a href="https://linkedin.com/in/tim-harpe">LinkedIn</a>
</p>

## cloudipam

Self-hosted IP address management. Ask for a size, get the next free range. PostgreSQL itself refuses overlaps, even when two pipelines ask at the same moment.

<a href="https://github.com/Nevana/cloudipam">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/cloudipam-dark.svg">
    <img src="assets/cloudipam-light.svg" width="100%" alt="The same request for a /24 through the command line, OpenTofu and Crossplane. Each one gets the next free range of the stage dev.">
  </picture>
</a>

| Repository | What it does |
| --- | --- |
| [**cloudipam**](https://github.com/Nevana/cloudipam) | The server: one Go binary with a REST API, a web UI and a command line |
| [**terraform-provider-cloudipam**](https://github.com/Nevana/terraform-provider-cloudipam) | Allocate a range in the same OpenTofu plan that creates the network |
| [**provider-cloudipam**](https://github.com/Nevana/provider-cloudipam) | Allocate ranges as Kubernetes resources with Crossplane |

It is still an alpha. The [live demo](https://demo.cloudipam.dev) runs entirely in your browser, so you can't break anything.

## Kantinen-Swipe

<a href="https://kantinen-swipe.pages.dev">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/kantinen-dark.svg">
    <img align="right" src="assets/kantinen-light.svg" width="300" alt="A stack of canteen dishes. Spaghetti and currywurst are swiped right, the sprouts are swiped left.">
  </picture>
</a>

Today's canteen menu as a stack of cards. Swipe right for yes, left for sprouts.

- Filters for vegetarian, vegan and pescetarian
- Estimated calories, protein and fat on every card
- Plain JavaScript with zero dependencies
- Type `mahlzeit` and see what happens

[**Start swiping**](https://kantinen-swipe.pages.dev) (in German) · [Code](https://github.com/Nevana/kantinen-swipe)

<br clear="both">

## My year in blocks

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/year-dark.svg">
    <img src="assets/year-light.svg" width="900" alt="My GitHub contributions of the last year as an isometric landscape, one block per day.">
  </picture>
</p>

## What I work with

| | |
| --- | --- |
| **Clouds** | Google Cloud, Microsoft Azure, Cloudflare |
| **Platform** | Kubernetes, Docker, Helm, Crossplane |
| **As code** | OpenTofu, Terraform, Ansible, GitHub Actions |
| **Languages** | Go, Python, JavaScript, SQL, shell |

<p align="center">
  <sub>Every picture here is drawn by <a href="scripts/render.py">one Python script</a>, and the year is redrawn every night.</sub>
</p>
