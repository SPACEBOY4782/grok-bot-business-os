# Grok Bot Business OS

A Korean hair salon in Bangkok, and a sister nail & lash studio, run with a team of Grok Bots, plus an AI webtoon fitness channel.

I own a Korean hair salon in Bangkok and a sister nail & lash studio. I am not a developer. I run the businesses with Grok Bots: one compiles the nightly sales report, another answers booking chats while we are closed, others design campaigns and keep a content channel posting on schedule. I approve what goes out. The bots never see a password.

## The bot team

Jarvis is the control tower. I give it the work, and it routes each job to the bot that owns it.

```mermaid
flowchart TD
    Me[Me, salon owner] --> Jarvis[Jarvis, control tower]
    Jarvis --> GM[General Manager bot]
    Jarvis --> OPS[Ops bot]
    Jarvis --> CSA[Customer Service Agent]
    Jarvis --> CN[CARD NEWS]
    Jarvis --> MEBot[ME, personal errands]
    Jarvis --> FAM[FAMILY]
    Jarvis --> INT[Interpreter]
    Jarvis --> PM[Projects Manager]
    Jarvis --> ADS[Ad Spend Watch]
    CN --> TSF[The Strength File]
```

- **General Manager bot** — general manager for the salon.
- **Ops bot** — nightly sales reports (POS export, then Excel to Google Drive), the monthly tax-invoice compile, the HR and pay cycle, meeting agendas, and marketing posters and captions.
- **Customer Service Agent** — answers Messenger and LINE booking and inquiry chats overnight, autonomously, from 20:00 to 10:00 Bangkok time. During the day it drafts replies for me to send.
- **CARD NEWS** — runs The Strength File, and refills the Buffer queue each night so Instagram and Threads stay on schedule.
- **ME** — personal errands and warranty follow-ups.
- **FAMILY** — my son's school admin.
- **Interpreter** — translation when I need it.
- **Projects Manager** — a Notion project board, with rooms where bots claim tasks.
- **Ad Spend Watch** — watches Meta ad spend once a campaign is live.

## What this actually produces

- A nightly sales report, every day.
- A monthly tax-invoice compile of the prior month's receipts, gathered and checked by the bots.
- A bilingual Thai/English holiday color promo with all-in pricing, designed with the bots.

## The Strength File

[The Strength File](https://www.instagram.com/thestrengthfile/) is a Shiba-dog webtoon series about evidence-based strength training. The current arc is called Desk Dog: short vertical videos, written and composited by the bots, captioned, then queued in Buffer.

The renderer, sound effects, and stills from recent episodes are in [`strength-file/`](strength-file/).

## Rules I give my bots

- Nothing gets sent or published without my approval.
- Bots never see passwords.
- Drafts are the default. A finished report, a reply, a poster, or a scheduled post still waits for me.

## What I would do with Ultra

I would make more Desk Dog episodes, extend customer-chat coverage into the daytime, and package this salon setup so other salon owners can run the same kind of operation.
