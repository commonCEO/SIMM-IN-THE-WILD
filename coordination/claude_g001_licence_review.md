# Licence review: Simm G001/G002 made with Higgsfield (Fable, 3 Dec 2026)

Research only, from public web pages read on 3 Dec 2026 by a research helper in this session. Quotes are short
fragments. Not legal advice and not clearance. Nothing was uploaded, signed or sent to anyone for this review.

## What was used

- Higgsfield (the user's paid "basic" plan): a Seedream 5.5 turnaround image from a crop of the approved concept, a
  Hunyuan3D v3 multi-view mesh, and a Meshy auto-rig test (the auto-rig is not in the game files; G001/G002 use
  SimmRig).

## Findings (evidence)

1. **Higgsfield Terms of Use** (higgsfield.ai/Terms-of-Use-Agreement, "Last updated: October 23, 2026"):
   - §4.4 "Company does not claim ownership of any of your Inputs or Outputs, nor does it restrict your commercial
     use of Outputs." A help-centre page (undated) says commercial rights are not tied to a plan; paid plans remove
     watermarks; indemnification is Enterprise-only.
   - §4.4: Inputs and Outputs "may be used by Company to train" its models. The only opt-out is deleting content or
     the account, and §16.5(c)(iii) says content already used for training is not removed. **The concept crop
     and the turnaround are already uploaded.**
   - §5.2(iv): Outputs may not be used to train other AI models. No restriction found on games or redistribution;
     §4.4 allows transferring or sublicensing rights in Outputs. No attribution needed.
   - §5.5: disclose AI generation where the law requires. §13.2: no warranty of non-infringement.
   - §8: users must follow upstream model providers' policies, and "where those policies are more restrictive, the
     more restrictive terms govern". The providers and their terms are not listed.
2. **Hunyuan3D (Tencent).**
   - The open Hunyuan3D 2.1 licence (GitHub, June 2025) "DOES NOT APPLY IN THE EUROPEAN UNION, UNITED KINGDOM AND
     SOUTH KOREA", and §5(c) extends that to Outputs. It also says "Tencent claims no rights in Outputs".
   - **No licence text was found for Hunyuan3D v3**, the version used. One secondary article says v3 is API-only and
     runs under Tencent Cloud terms instead; Tencent Cloud's AI Service Terms (updated 2026-06-17) give the customer
     the AI output and ask for an AI label and human review. That customer is Higgsfield or its host, not the
     studio. Not confirmed from Tencent.
3. **Seedream (ByteDance/BytePlus):** the terms pages did not load in text form; nothing verified.
4. **Meshy:** paid-plan customers own their output; free-plan output is CC BY 4.0 with credit to Meshy. Here Meshy's
   customer is Higgsfield, whose plan is unknown. The page showed "Last Updated: December 4, 2026", a day after the
   read date; treat that date as unverified. The game files do not use the Meshy rig.
5. **Steam** (partner.steamgames.com content survey): pre-generated AI content that ships in the game must be
   described in the survey, and the developer promises it is not infringing. Press reports say this shows on the
   store page; the Steamworks page itself did not say so.

## Risks (interpretation, not evidence)

- **Biggest open point: Hunyuan3D v3 in the EU.** If v3 were under the 2.x-style community licence, use of its
  outputs in the EU would be unlicensed. If it is API-only under Tencent Cloud terms, that exclusion probably does
  not reach Higgsfield users. The studio cannot see which applies.
- Higgsfield §8 could import upstream restrictions the studio has not seen.
- Higgsfield may train on the uploaded concept art; that cannot be undone now.
- Purely AI-generated output may have no copyright in the EU, which weakens exclusivity but does not block use.

## Suggested actions for the user (decisions, not done by Fable)

1. Ask Higgsfield in writing which licence governs Hunyuan3D v3 outputs for EU users, and which upstream terms §8
   brings in. Keep the reply with the asset records.
2. Plan a Steam AI-content disclosure for the character.
3. Decide whether future concept art may be uploaded, given the training clause.
4. Keep the provenance chain (concept, turnaround, raw GLB, scripts) in the repo, as now.
