# Research edition 49 RC1

Prepared 16 December 2026 for review. This is a candidate snapshot of the study and its supporting material. Publication, historical priority, independent human review and external replication remain open.

## Relation to the earlier technical report

The [v3.5 report](https://github.com/spankyed/apack-clock/releases/tag/report-v3.5) documents JavaScript time services, their contracts and experiments. This study asks when virtual time is faithful for a particular observation or decision. It draws on the earlier client and identifies when the mathematical model and the public controller expose different information. Existing API guarantees remain those of the [pinned temporal contract](reproduction/vendor/docs/temporal-contract.md).

## Changes to the reading copies

* The proof guide separates a real controller’s implicit read on registration from a serial experiment. Section 8 specifies which service slot matters. The calendar distinguishes a fixed cutoff from the earlier cutoff that cancellation can impose.
* The field guide now orders costs by changed attempt bits and distance moved. Both minimum costs dominate (1, 1). The prior wording reversed the comparison. The minima, traces and decisions are unchanged.
* The developer edition identifies already registered work and locates the floating-point step immediately above 64. Its JavaScript examples are unchanged.
* The [literature comparison](paper/literature.md) credits earlier state identification and search results. It gives a two-way reduction under a shared family of charged groups and spells out a limit on primary-source access. The search establishes no historical priority.
* The [replay](reproduction/README.md) adds direct checks against the recorded answers and proof record. Six of 24 submissions repeated existing decision logic, leaving 18 qualifying families against a target of 22. Six of the 14 qualifying clients that passed the punctual test could fail under another admitted schedule. These fractions describe this challenge alone.

## Provenance and rights

The clock source, temporal contract and experiment C consumer are byte copies from [revision 47c192152f04](https://github.com/spankyed/apack-clock/tree/47c192152f040a6dedfd7d94dd865e4c47903510). The [MIT](reproduction/LICENSE-MIT) and [Apache 2.0](reproduction/LICENSE-APACHE) texts accompany those materials. The local harness maps public imports to those sources. It has no package release number. This candidate assigns no new license to the manuscript or research materials.

The article describes AI assistance. The additional checks, source comparison and editing also used AI. The developer evidence excerpts document the original edition. The corrected research reading copy and its companion use the clarifications above. Selected proof notes carry their original theorem labels. Links to working files outside this distribution have been removed.
