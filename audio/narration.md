# SHELF: A Synthetic Harness for Multi-Task Bibliographic Benchmarking

By Michael J. Bommarito the second.

## Abstract

Libraries and archives manage large collections with limited staff and computing budgets, yet common benchmarks do not systematically test their bibliographic work. They need to know which methods work for their tasks and what those methods require to run. SHELF, the Synthetic Harness for Evaluating L L M Fitness, addresses this gap. It is a Python system that turns labelled taxonomies, writing specifications, and a generation budget into controlled benchmark data and evaluation tasks. This first release contains 62,899 model-written documents based on Library of Congress vocabularies, with tasks for classification, clustering, retrieval, pair classification, and instruction retrieval.

We compare term frequency, T F I D F, B M 25, popular encoders, and, on subject classification only, zero-shot decoders. Each method appears only on tasks that support it. Subject classification reaches 0.8887, while genre-form classification reaches only 0.2605, and several pair and clustering tasks remain near chance. Sparse methods remain competitive on classification, while T F I D F is the fastest measured arm in the subject timing experiment. SHELF also varies bibliographic facets independently and can generate new, verifiably unseen documents after a model's training cutoff. Comparisons with L C S H Bench and Project Gutenberg show that model rankings transfer more reliably than absolute scores, but SHELF scores do not estimate accuracy on production catalogue data. We release all source code and data under permissive licenses on GitHub and Hugging Face.

## Section one. Introduction.

Benchmarks should help users choose a model for their tasks, but that choice becomes difficult when no benchmark covers their work, or when a leaderboard score does not predict performance under their constraints.

Libraries and archives face both of these issues. They need to know which methods can classify, cluster, retrieve, and pair documents by subject, genre, geography, audience, or register, and what each method requires to run. And they need to do this across large collections, typically with limited staff and computing budgets. Yet common benchmarks do not systematically test bibliographic work, so libraries lack evidence that is both task-relevant and cost-aware.

At the same time, bibliographic tasks are useful measures of general fitness. A model that cannot classify, cluster, retrieve, or pair documents by subject, genre, geography, audience, or register likely has practical limitations that an aggregate score may hide. In particular, a model that cannot distinguish what a document is about from how it is written is likely to make serious mistakes when drafting or summarizing. While success on these tasks does not establish general fitness, failure can identify limits that matter well beyond bibliographic work.

The Massive Text Embedding Benchmark, M T E B, the best-known benchmark in this area, measures model performance broadly, yet it does not include bibliographic tasks. Across all 1,451 task definitions in version 2.20.4 of the M T E B package, there is no Library of Congress, Dewey, MARC, or cataloguing task. We checked this by searching the name, description, type, and domains of every task definition on the twenty-ninth of August, 2026. Two names mislead. A task called L C C Sentiment Classification uses the Leipzig Corpora Collection, not the Library of Congress classification, and the one task matching the word catalogue retrieves beverage marketing documents.

Here enters SHELF, the Synthetic Harness for Evaluating L L M Fitness. SHELF generates bibliographic benchmark data when real labelled text is scarce, expensive, or contested. The software takes a labelled taxonomy, writing specifications, and a generation budget, then writes labelled documents and builds evaluation tasks.

The current release includes one dataset made with this system. It uses Library of Congress vocabularies and varies subject, genre, audience, register, geography, and length. We ask which sparse methods, encoders, and decoders can support the resulting bibliographic tasks, although not every method supports every task. Every benchmark score in this paper comes from this released dataset. The only exceptions are the external validation experiments, which show why we do not apply its scores to other datasets.

Library cataloguing makes this a harder problem, but also a real one. SHELF uses 21 broad Library of Congress Classification classes and 133 genre and form labels. Cataloguers do not always assign the same subject headings to the same work, as the L C S H Bench concordance study later quantifies.

Two projects have begun to fill that gap with real catalogue records. Those records carry a further problem, though: what a cataloguer assigned is bound up with who catalogued it, when, and in what language. Genre and subject also move together in natural collections, so a corpus of real records cannot tell you whether a model reads the subject or reads the register.

SHELF therefore generates documents instead of collecting existing catalogue records. Each document is written to a specified subject, genre, audience, register, and other bibliographic facets. This control lets us vary facets separately, even when they often occur together in natural collections. SHELF also varies the writing model, prompt style, and sampling settings, so the source of each document is measured rather than hidden.

The released dataset contains 62,899 documents from 25 models and records how each document was generated. Its factorial subset contains 18,345 documents from 15 models and four prompt styles, covering all 60 model and prompt pairings. Temperature ranges from 0.6 to 1.2, and nucleus-sampling probability ranges from 0.85 to 1.0. Researchers can use this subset when an analysis requires tighter control over the writing model and bibliographic facets. The corpus section describes the subset and the split protocol.

All released SHELF documents were generated in or after November 2025, and every embedding checkpoint evaluated here predates them, so the documents are out of sample for the embedding panel. This claim does not cover the later decoder models. Future models may be trained on this public release, but SHELF can then generate another dataset after those models' training cutoffs while preserving the same labels and task design. The new documents will be verifiably unseen, although generation after a cutoff does not remove source bias.

The current evaluation turns those controlled documents into five kinds of task: classification, clustering, retrieval, pair classification, and instruction retrieval. Together, they cover subject, topic, genre, audience, register, and geography. The task inventory table lists every task variant, metric, and evaluated method family, while the 25 configurations span sparse methods, early sentence encoders, and recent small and mid-size embedding models.

The results separate easy labels from hard ones. Subject classification reaches 0.8887, while classification across 133 genre forms reaches 0.2605. Subject retrieval reaches 0.7104, but genre-form retrieval reaches 0.1173. Register and audience pairs remain near chance. Sparse methods compete with dense encoders in classification and trail them in retrieval. The separate tasks show which formulations and label spaces current embeddings can use.

Machine-written data still require an external check, so we compare the subject tasks with Project Gutenberg passages and L C S H Bench catalogue records. SHELF produces similar model rankings, but absolute scores do not transfer between the corpora. We use this result to bound the benchmark claim, not to define the benchmark. The released dataset supports model comparison and diagnosis, not estimates of production accuracy.

In sum, this paper makes five contributions. First, a system that turns a labelled taxonomy, controlled writing specifications, and a generation budget into bibliographic benchmarking data and evaluation tasks. The released code can write a fresh dataset after a future training cutoff. Second, an evaluation dataset of 62,899 documents from 25 models. Of these, 20,367 are specification-backed, including an 18,345-document generator-balanced factorial component, so the writing model is a reported axis rather than a nuisance. Third, an evaluation spanning five task formulations and six bibliographic facets, with stored results for 25 model configurations. Fourth, measurements of task difficulty, label leakage, model headroom, and failed task designs. And fifth, a bounded external check of subject scores and model rankings against two natural corpora.

## Section two. Related work.

Automated subject cataloguing. Predicting a classification from a subject heading is not a new task; Frank and Paynter described it in 2004. Annif provides an open-source system for automated subject indexing, and SemEval 2025 Task 5 evaluated subject tagging over roughly 100,000 English and German catalogue records.

The nearest neighbour to this paper is L C S H Bench, released in June 2026: 22,346 books in 15 languages from the Harvard, Columbia, and Princeton catalogues, admitted only when two agencies agreed. Its concordance study over 465,187 works is the strongest published statement of how far cataloguers disagree. 93.3 percent share a concept-level heading, but only 39.4 percent assign identical sets.

That line of work assigns headings to real records at extreme label scale. We measure how well a representation separates classes under a design that fixes the confounds. The questions differ, so L C S H Bench is useful here as a test corpus rather than as a competitor. We use it that way in the external validation section.

Embedding benchmarks. M T E B and the Benchmarking Information Retrieval collection, BEIR, have shaped the field. The Massive Multilingual Text Embedding Benchmark extended it to more than 500 tasks and more than 250 languages. HUME measured human performance on 16 M T E B datasets and found only a small gap between the human average and the best model. The Embedder's Dilemma compares 26 embedding models from 118 million to 14 billion parameters with ten language models, and finds that the best aggregate scores are close, while cost and task-level strengths differ sharply. Our smaller encoder set does not test that frontier, a limit stated in the limitations section.

Domain-specific benchmarks. Fin M T E B finds that general rank does not reliably predict finance-task rank. CaseHOLD likewise builds a domain task because existing legal tasks did not expose the intended gap.

Raji and colleagues warn against benchmarks that claim to measure broad constructs. Bean and colleagues review 445 benchmarks and find recurring weaknesses in construct validity. Bowman and Dahl include reliable annotation among their criteria. SHELF does not yet meet that criterion, as we acknowledge in the limitations section.

Model-generated evaluation data. Generating a corpus for evaluation is less common than generating training examples. E5 Mistral trained on hundreds of thousands of model-written examples and achieved strong benchmark results without labelled data. PhantomWiki generates a fresh, factually consistent corpus on demand rather than using a fixed dataset. YourBench takes the opposite route and generates evaluation sets from a user's own documents with language models, which makes the corpus cheap to refresh and leaves its label semantics dependent on the generator.

Gill and colleagues provide a direct warning. They wrote model versions of two reading-comprehension datasets and found them valid by the annotation guidelines, yet easier for models than the human-written originals. They call for direct tests of the practice. The external validation section provides one, and its transfer results support part of their criticism.

A second objection is source bias: neural retrievers rank model-written text above equivalent human text, by a wide margin. Our corpus is written by machine throughout, so source bias may affect the reported model rankings by an unknown amount. We return to this in the limitations section.

Majurski and Matuszek show that written benchmarks grounded in real documents can reproduce rankings from human-curated benchmarks. The ranking transfer section tests that claim here.

Contamination. Synthetic generation is often defended as a guard against contamination, and that defence is weaker than it looks. G S M one K showed accuracy drops of up to eight points on a fresh test set built to match an old one. Work on rewritten samples showed that a model trained on such a test set stays undetectable by n-gram overlap, which defeats the usual decontamination check.

We claim only what timing buys. The released SHELF documents postdate the evaluated embedding checkpoints, and the system can generate new records after a future model's training cutoff. These properties protect against direct overlap, but neither removes source bias. The unlikely combinations in the factorial design do something different: they test whether a method can separate facets that usually move together.

Instruction-conditioned retrieval. Instruction-following retrieval is covered by FollowIR and NevIR. FollowIR finds that existing retrieval models often fail to use detailed instructions; many instruction-aware retrieval models score below zero on its paired measure. NevIR finds bi-encoder and sparse systems at or below random performance. CoDeR measures the fraction of queries whose top-k results contain evidence that violates a stated constraint.

Together, this work leaves a clear gap. Cataloguing benchmarks use real records at large label scale, while general embedding benchmarks cover many tasks but not bibliographic work. Model-generated benchmarks show what controlled data can provide, but also why source bias and contamination claims require care. SHELF joins these lines without replacing them. It uses controlled generation to separate bibliographic facets, compares sparse methods and encoders across compatible tasks, and adds a subject-only decoder comparison. It then checks subject rankings against natural corpora, so those comparisons bound what the synthetic scores can mean. That combination, control inside SHELF and calibration outside it, is the basis of the evaluation that follows.

## Section three. Corpus and evaluation protocol.

Corpus composition and splits. The subset called "all", released on Hugging Face, contains 62,899 documents and is the corpus used for the main classification, retrieval, clustering, and headroom results. It combines 42,532 documents generated in late 2025 with 20,367 documents generated in August 2026. The two components share the same principal label spaces but differ in provenance. The original records predate stored specifications and retain their stratified document-level sixty, twenty, twenty splits. The later records carry specifications and use stratified sixty, twenty, twenty splits grouped by specification I D. The pooled configuration preserves each document's source split. Consequently, the specification-level leakage guarantee applies to the later component, not to the pooled corpus as a whole. All reported runs use seed 42 and body text only.

The generator-balanced component, called v zero four core, contains 18,345 of the later documents. Claims that depend on factorial control or generator balance name that component explicitly; claims reported on the full subset use the full 62,899-document corpus.

Each such document begins as a specification: a subject class, a genre and form, a set of topics, an audience, a register, a geographic region, and a target length. The specification is hashed, and that hash is the document's specification I D.

Two properties follow from this. Every writing model receives the same specification, so a difference between models is a difference in writing rather than in assignment. And every document that shares a specification I D is a separate version of one brief, so those versions can be kept together when the corpus is split.

Splitting at the document level puts near-duplicate versions of the same brief on both sides of the split. In a pilot corpus of 600 specifications, each written by eight generators, 598 specifications straddled a split that way. Grouping on specification I D leaves none straddling.

Independence by construction. The facets are drawn independently. A natural corpus cannot guarantee this, because subject, genre, and register are typically correlated. SHELF instead contains combinations unlikely to occur in most collections: a technical puzzle set about agricultural conservation and quantum mechanics, professional sermons about networks and biotechnology, and casual maps about ecology and geology. These are real examples from the generator-balanced slice, not invented illustrations.

That slice is also balanced across writing models. The measured association between writing model and label is negligible: Cramér's V is 0.016 for subject class and 0.027 for genre category. We name the slice because the figure belongs to it. Across the wider v zero four generation, which adds single-generator supplementary documents, subject-class association rises to 0.037, and any claim resting on generator independence should cite the core slice.

If genre and subject usually move together, a model that reads only the register will score well on a subject task, and the benchmark cannot tell you which it read.

Scale and generation models. The balanced component holds documents from 15 current-generation models across 11 laboratories: Anthropic, OpenAI, Google, Alibaba, DeepSeek, Zhipu, Moonshot, MiniMax, Meta, Mistral, and x A I, with the largest single model at 9.24 percent. For comparison, E5 Mistral used one model and Cosmopedia used one model.

The aggregate corpus is not generator-balanced: its largest writing model supplies 47.7 percent of the documents. Thus scale describes the aggregate corpus, while generator balance describes the factorial component. We name the component when a result depends on that balance.

A third slice, called transfer Gutenberg, holds 3,016 Project Gutenberg passages. These passages are human-written and human-catalogued. We use them only to test whether model rankings from SHELF carry over to natural text. We do not include them in the main corpus, because doing so would erase the distinction that the transfer test is meant to measure.

The document-length table gives words per document for four slices. The full SHELF subset of 62,899 documents has a mean of 612 words and a median of 326, with a standard deviation of 782; the shortest document has a single word, the 5th percentile is 34 words, the 95th is 2,369, and the longest is 6,203. The generator-balanced core is similar, with a mean of 548 and a median of 341. The 3,016 Gutenberg passages are tightly clustered, with a mean of 480, a median of 449, and a range from 184 to 896 words. The 4,924 L C S H Bench records are much shorter, with a mean of 140 words and a median of 95.

SHELF is right-skewed by design: the eight target-length categories run from a median of 18 words for micro to 2,985 for extended, and the short and medium categories together hold nearly half the corpus. The shortest documents are one-line micro-length forms such as prayers and greeting cards; 28 documents have ten words or fewer. The three corpora also differ in shape. Gutenberg passages are fixed-size extracts that cluster between 400 and 700 words, while L C S H Bench records are catalogue metadata with a median of 95 words. The 200-word truncation in the external validation section controls for that difference.

Quality control. Every document was checked before it entered the released corpus. The checks required a parseable response in the requested language and length range. They also rejected refusals, near-duplicates, documents that missed their assigned topics, and documents that stated their own catalogue labels.

The first version of the label check flagged 15 to 20 percent of the documents, but most of those flags were false. It treated any use of a label as self-labelling, so ordinary phrases in the text could trigger it. We narrowed the check to places where a label was presented as a label, such as a heading, a term followed by a colon, or a taxonomy code in parentheses. The revised check flagged 2.48 percent of the earlier corpus and less than 0.5 percent of the newer corpus.

One generation failure was more serious. For one model, 14.6 percent of calls returned reasoning tokens but no document, mostly on requests for short text. We increased the output-token allowance and removed every affected record. Both corrections changed which documents entered the release. Researchers who reproduce this work should check how each provider handles reasoning tokens, thinking budgets, and output-token limits, especially when requesting short documents.

Evaluation protocol. The task inventory table lists every task in the paper, in six rows. The first five are released SHELF benchmark formulations, and the sixth is a separate decoder comparison. Classification predicts one label, with subject, genre category, genre form, and register variants, scored by macro F one. Clustering recovers label groups for subject, genre form, register, and geography, scored by adjusted Rand index. Both are evaluated with term frequency, T F I D F, and encoders. Retrieval ranks documents for a subject, genre category, or genre form label, scored by n D C G at ten. Pair classification scores a document pair on six variants: same subject, same topic, topic overlap, same genre form, same register, and same audience, scored by A U C. Instruction retrieval asks for documents that match one facet and differ on another, with four variants such as same subject but different form, scored by n D C G at ten. Those three formulations are evaluated with T F I D F, B M 25, and encoders. The decoder reference row predicts a subject label without SHELF examples, scored by macro F one, using four decoder models. Not every method supports every formulation.

Panel size changes with the formulation. Classification and clustering use 25 configurations. Retrieval also uses 25, replacing term frequency with B M 25. Instruction retrieval uses the same 25 retrieval-compatible methods. The released pair configurations come from an earlier 21-model sweep. The cross-corpus analysis counts 24 distinct embedding models, or 25 for pairs, after accounting for task-specific methods. The masking analysis uses the 21 models for which every required arm was run.

The model comparison uses frozen encoders. For classification, we fit scikit-learn version 1.8.0 logistic regression on the training embeddings, with class-balanced weights, a maximum of 1,000 iterations, seed 42, and otherwise default settings. We report macro F one on the test split. For retrieval, test documents are queries and the training and validation documents form the search corpus; rankings use cosine similarity and are scored with n D C G at ten. For clustering, we apply k-means to normalised test embeddings with k set to the number of labels, and report adjusted Rand index. Pair tasks use cosine similarity and report A U C, which does not require choosing a decision threshold. Exact checkpoint names, package versions, corpus checksums, and per-task result files are in the evaluation repository on GitHub.

## Section four. Benchmark results.

We evaluate 25 configurations on SHELF classification and clustering tasks. The panel includes lexical methods and encoders from 22 million to 596 million parameters. Four encoders were released in 2025; one appears at two context lengths, so they account for five configurations. We report macro F one for classification and adjusted Rand index for clustering. An adjusted Rand index near zero means that the clusters are no better than a random partition. We keep the two metrics separate because they measure different tasks.

Evaluated methods. The lexical baselines are term frequency and T F I D F, both reduced with truncated S V D. B M 25 is included only on tasks that support its scoring interface.

The encoder panel begins with BERT, RoBERTa, and DistilBERT, used as frozen backbones with mean pooling. It also includes MiniLM, M P Net, the B G E, E5, and G T E families, G T R T5, and Instructor. This range lets us compare early sentence encoders with models trained more directly for embedding and retrieval.

The panel also includes two masked-language models from the O G Bert family, trained on the OpenGloss synthetic dictionary corpus. We label the published 110 million parameter model and the smaller 36 million parameter model as O G Bert 110 M and O G Bert 36 M. Their model cards on Hugging Face document the training data and checkpoints.

Four encoders in the panel were released in 2025: Granite small r2 at 48 million parameters, G T E ModernBERT at 149 million, EmbeddingGemma at 308 million, and Qwen3 Embedding at 596 million. We run G T E ModernBERT with context limits of 2,048 and 8,192 tokens to measure the effect of that limit. The largest of these newer encoders has 596 million parameters; the largest older encoder in the panel has 335 million. Thus, the panel remains a comparison among small and mid-size encoders; it does not compare them with frontier-scale models.

We do not add the query or document prefixes recommended by individual model cards. Every encoder receives the same unprompted input. This keeps the protocol consistent, but it may understate models that depend on those prefixes and may affect their order in the tables.

Classification. The classification table lists all 25 configurations with their macro F one on the pooled corpus for four tasks: subject with 21 classes, genre category with 14, genre form with 133, and register with 8, ordered by the subject task. EmbeddingGemma 300 M leads three of the four columns, with 0.8887 on subject, 0.7988 on category, and 0.2605 on genre form. Qwen3 Embedding is second on subject at 0.8823, and T F I D F with S V D is third at 0.8686 while leading the register column at 0.6358. The large and 2025 encoders follow above 0.85, the base and small variants fill the middle from 0.85 down to 0.81, and MiniLM, BERT, DistilBERT, and the O G Bert models trail. RoBERTa is last on subject at 0.6715 and on genre form at 0.0734. Every genre-form score is low, and the register column is compressed and reorders the field, with BERT and DistilBERT near its top.

The word-frequency baseline is competitive. T F I D F leads the register task, comes third on the 21-class subject task, and sits mid-table on genre form. BEIR established that B M 25 is hard to displace in zero-shot retrieval, and Fin M T E B reported bag-of-words beating every dense model on financial semantic similarity. Our results reproduce that pattern.

Model size buys less than expected. Models at 335 million parameters and above occupy ranks two, four, seven, and fifteen on the subject task. Three sit behind a sparse baseline with no parameters to speak of.

Clustering. The clustering table gives the best model, best score, and median adjusted Rand index for each of the four clustering tasks over 25 configurations on the pooled corpus, where zero is chance. Subject clustering is led by Qwen3 Embedding at 0.5152, with a median of 0.3439. Genre form is led by EmbeddingGemma at only 0.0921, with a median of 0.0484. Register is led by RoBERTa at 0.0678, with a median of 0.0110. Geography is led by G T R T5 base at 0.0068, with a median of 0.0025. These are single-run values at seed 42. The rank-agreement analysis later in the paper uses each model's median over five seeds instead, because clustering is seed-sensitive: under that measure, the subject task's best and median become 0.5247 and 0.3456.

Geography and register do not separate the current models: their best scores are 0.0068 and 0.0678. Genre form separates them only weakly, with a best score of 0.0921. Subject clustering is the only useful leaderboard among the four, reaching 0.5152 and spreading the field.

Retrieval, pair classification, and instructions. The remaining released formulations rank or score documents rather than assign a label. Three tables report them in turn.

Retrieval. The retrieval table gives the best model, best score, panel median, and B M 25 score, all in n D C G at ten, for each of the three retrieval tasks over 25 configurations. Subject retrieval is led by Qwen3 Embedding at 0.7104, with a median of 0.5988, while B M 25 scores 0.4533. Genre-form retrieval is led by E5 base at only 0.1173, with a median of 0.0947 and B M 25 at 0.0585. Category retrieval is led by RoBERTa at 0.4968, with a median of 0.4247 and B M 25 at 0.2704.

Genre form is as hard to retrieve as it is to classify: the best model reaches 0.1173, against 0.7104 for subject. Classification and retrieval both identify genre form as the harder label space.

RoBERTa leads category retrieval despite ranking last on the subject and genre-form classification tasks. Because raw RoBERTa lacks sentence-level similarity training, we treat this as a task-specific result rather than evidence of generally stronger representations.

B M 25 ranks 23rd, 24th, and 25th of 25 on the three retrieval tasks. T F I D F leads the register classification task and ranks third on subject, so sparse strength is task-specific.

Pair classification. Each pair task is a balanced binary decision: 2,000 positive and 2,000 negative pairs. We report A U C because it measures how well cosine similarity orders positive above negative pairs without selecting a threshold on the test set. B M 25 has no embedding, so its pair score is the mean of the B M 25 score of each document used as a query against the other.

The pair classification table gives the best and median A U C over 21 models, including B M 25, for each of the six pair tasks, where chance is 0.5. These use the released pair configurations, which come from the original corpus component rather than the aggregate corpus used elsewhere in this section. The 21 models are the classification panel without the five 2025 encoders, plus B M 25. Same subject has the highest best score at 0.8474, with a median of 0.6981. Same topic reaches 0.8163 with a median of 0.7156. Topic overlap reaches 0.8282 and has the highest median, at 0.7195. Same genre form reaches 0.6579 with a median of 0.6220. Same register reaches only 0.5718 with a median of 0.5316, and same audience reaches 0.5519 with a median of 0.5337.

Models distinguish pairs by subject, topic, and topic overlap, with median A U C from 0.70 to 0.72. They distinguish genre form less reliably, at 0.62, while register and audience remain close to chance.

Four thousand pairs are not four thousand independent observations, because they are built from far fewer documents and each document can appear in several pairs. We therefore bootstrap documents rather than individual pairs. When a document is resampled, we include every pair that contains it. Rebuilding the same-subject task on the pooled corpus and bootstrapping that way gives 0.8309, with a 95 percent document-clustered interval from 0.8093 to 0.8511, for the best model.

The 0.8474 in the table comes from the released pair configurations, which are mined from the original corpus component; the 0.8309 is the same task mined from the aggregate corpus. The two corpora produce different pair sets and different scores. The table uses the released configurations because readers can download them.

Instruction retrieval. The instruction retrieval table gives the best model, best score, and median n D C G at ten over the same 25 configurations as the retrieval table, for four instruction-conditioned tasks, each of which asks for documents matching one facet while differing on another. Same subject with a different form reaches 0.6474 with Qwen3 Embedding, with a median of 0.4964. Same topic with a different subject reaches 0.2030 with B M 25, with a median of 0.1786. Same form with a different subject reaches only 0.0764 with RoBERTa, with a median of 0.0433. Same audience with a different register reaches 0.0805 with G T E ModernBERT at 8,192 tokens, with a median of 0.0573.

Instructions anchored on subject are followed to a useful degree; instructions anchored on form or audience are not. The 2025 encoders lead the subject-anchored task: Qwen3 Embedding reaches 0.6474, against 0.5496 for T F I D F, the best of the older methods. This resembles FollowIR, where many instruction-aware retrieval models scored below zero on the paired measure. The present task does not isolate instruction following from the strength of the underlying label signal.

Task difficulty and headroom. The subject task has 21 classes, while the genre-form task has 133. We score all 25 configurations on both tasks, using the same corpus and documents. This lets us ask two separate questions: how much harder is genre form, and does it change the order of the models? The two relevant columns appear in the classification table.

Differences between tasks. Genre form is much harder. The best score falls from 0.8887 on subject to 0.2605 on genre form. Every model loses between 0.60 and 0.70 points, and the mean falls from 0.8226 to 0.1698.

This is not an artifact of unseen classes. All 133 forms appear in every split, the rarest form in the test split has 25 documents, and the same documents carry both labels.

Agreement in model rankings. The difficulty changes, but the model order mostly does not. Across the 24 distinct models, the two tasks have a rank correlation of 0.815, with a bootstrap interval from 0.58 to 0.94. A practitioner choosing among these models gets roughly the same order from either task.

Interpreting the genre-form task. Genre form is useful because it remains difficult, not because it produces a new model order. The top twelve subject scores span only 0.046, while every genre-form score remains low. A nearly saturated subject task can hide how much work remains; the genre-form task cannot. Its best score is only 0.2605.

An early partial run gave a different impression. The first nine completed models had a rank correlation of 0.450, but that group was small and skewed toward cheap models; none had more than 109 million parameters. After all models finished, the correlation rose to 0.815. The partial estimate had an interval that included zero and did not support a claim. We did not archive that run, so we do not report its interval.

Zero-shot decoder comparison. Cataloguers have not annotated a SHELF sample, so the benchmark has no human agreement rate or expert ceiling. We add a separate comparison with four decoder language models, which generate text one token at a time. We ask each model to assign a subject class to each of the 12,504 test documents.

These results are a separate zero-shot reference, not part of the 25-configuration main panel. They do not enter the rank analysis. The decoder models postdate the original public SHELF release and may have encountered it during training. Their results do not carry the temporal out-of-sample guarantee that applies to the embedding panel.

Classification results. The decoder table reports zero-shot 21-way subject classification over the same 12,504 test documents as the classification table, giving each model's parameter count, macro F one, and accuracy. Qwen 3.5 at 0.87 billion parameters scores 0.3822 macro F one and 0.3912 accuracy. Gemma 4 E2B at 5.12 billion scores 0.4557 and 0.4959. Qwen 3.5 at 2.27 billion scores 0.5075 and 0.5263. G P T 5.6 luna, whose size is undisclosed, scores highest among the decoders at 0.5860 macro F one and 0.6068 accuracy. A final row shows the best supervised encoder, at 0.30 billion parameters, reaching 0.8887. That encoder row is a supervised linear probe fitted on 37,795 labelled documents; the decoders see no labelled SHELF examples. The rows therefore do not compare representation quality: one method has a fitted classifier and the other does not.

The class names contain useful information. A uniform guess over 21 classes has an expected macro F one of 0.048. Every decoder scores well above that value and predicts all 21 classes. Without labelled SHELF examples, the models can connect document text with the meanings of the class names. This result does not show whether the models encountered Library of Congress labels during pretraining.

The supervised probe scores higher, but the comparison is not like for like. The best decoder reaches 0.5860 against 0.8887 for the best encoder, and that encoder has 0.30 billion parameters. The encoder arm fits a classifier on 37,795 labelled documents, while the decoder arm receives no labelled SHELF examples. In this experiment, the small supervised encoder scores higher than all four zero-shot decoders. The decoder results give a reference for the tested models and prompts, not a general zero-shot floor.

Prompt and generator effects. Prompt selection affects the scores. We selected the prompt and context limit for each model on the validation split. Across the tested settings, macro F one changed by more than 0.4 for one model, and different prompts worked best for different models. Using the chat template improved mean macro F one by a factor of two to three over raw completion. The table reports each model's best validation setting. The repository contains the full validation grid.

We find no consistent own-family advantage. Models in the G P T and OpenAI generator groups wrote 68.4 percent of the test split, so a G P T judge is largely reading text from its own family. Own-family accuracy differs from other-family accuracy by plus 0.0006, minus 0.0533, plus 0.0065, and plus 0.0271 for the four judges. The direction is not consistent. The pooled test split has twelve stored generator groups. Legacy metadata separates G P T and OpenAI, so these groups are not the eleven laboratories counted for the balanced component. Across the twelve groups, the six pairwise rank correlations between judges range from 0.622 to 0.902. The judges broadly agree about which groups of documents are harder, but these descriptive results do not identify the cause.

Measured inference rates. Accuracy alone does not determine which method to deploy. We measured local inference on the first 1,000 test documents. The neural inputs were capped at no more than 512 tokens from each model's tokenizer. The lexical model read the whole document. We discarded a warm-up pass and excluded model loading and classifier fitting. The rates come from one run, so they describe this harness and machine rather than each model's best possible throughput.

The timing table lists eight arms with their test macro F one, documents per second, and amortized milliseconds per document. T F I D F with a logistic head on C P U scores 0.8686 at 2,270.9 documents per second, or 0.44 milliseconds each. The three encoder-plus-probe arms run from MiniLM L6, at 0.8015 and 715.9 documents per second, through B G E small, to EmbeddingGemma 300 M, at 0.8887 and 119.2 documents per second. The four zero-shot decoders are far slower, between 9.4 and 20.3 documents per second, with G P T 5.6 luna over the A P I the most accurate at 0.5860 and the slowest at 106 milliseconds per document. Local rates use 1,000 documents on one host: T F I D F on C P U, encoders on an R T X 4070 Ti Super in batches of 64, and local decoders on that G P U one document at a time. The macro F one values use each method's frozen test configuration, and the final column is elapsed time divided by document count, not single-request latency.

The lexical baseline is strong on this task. T F I D F with a logistic head processes 2,271 documents per second on C P U and scores 0.8686. It trails the best encoder by 0.0201 macro F one and has nineteen times its measured processing rate. For supervised subject classification, T F I D F is a practical baseline when a system does not need reusable embeddings for other tasks.

The encoders show an accuracy and rate tradeoff. EmbeddingGemma 300 M improves macro F one by 0.0872 over MiniLM L6. Its measured processing rate is about one sixth as high. The table reports the tradeoff but does not assign a dollar or energy cost to it.

Parameter count alone does not determine processing rate. Gemma 4 E2B has 5.12 billion weights but processes 20.3 documents per second in this harness. Qwen 3.5 at 0.8 billion has 0.87 billion weights and processes 11.5. Architecture, implementation, and batching also affect processing rate. This comparison does not isolate their effects or predict rates on another system.

Input length changes the rate. The smaller Qwen model processes 9.6 documents per second at its frozen 2,048-token limit, compared with 11.5 at the 512-token cap. The larger Qwen model processes 7.2 whole documents per second, compared with 11.2 at the cap. The macro F one values in the table come from the frozen configurations. The 512-token rates for these two models therefore do not describe the exact configurations that produced those scores.

## Section five. Benchmark diagnostics.

The aggregate scores do not show what the models read or where a task fails. We test the most important sources of misleading performance before turning to external validation.

Surface label signal. SHELF documents often repeat words from their own labels. This surface signal can make a task easier without making the underlying representation better.

Measuring label terms. Count how often a document contains the exact name of its own label. Reported alone, the number has no clear meaning. A document about birds will contain the word birds, and it should; a corpus scoring zero would be a strange corpus. The number becomes readable when a natural corpus is measured the same way.

The surface signal table compares how often the subject-class name appears in its own document, in Gutenberg and in SHELF, both over the full text and over the first 200 words only. In Gutenberg, the natural corpus, the name appears in 9.0 percent of documents over the full text and 6.1 percent over the first 200 words. In SHELF, it appears in 23.4 percent over the full text and 19.1 percent over the first 200 words. Both corpora are running prose, and the 200-word cut means length cannot drive the comparison. The count is exhaustive over all 65,915 documents, so the figures are exact rather than sampled.

Real documents do name their own subjects, about 6 percent of the time at matched length. SHELF does it about three times as often. That excess is consistent with the higher within-corpus score, but this count does not estimate how much of the score difference it causes.

Removing the label terms. The count alone cannot tell us how much these terms affect a score, so we run two deletion tests. The masked arm removes every occurrence of a document's own label terms. Those terms are broader than the subject-class name counted in the surface table: they cover the subject-class name, the document's topic terms, and its genre form and category names, each with a frozen variant list of the plural and every token of five or more characters. The sham arm removes the same number of random tokens from the same document. Comparing the two separates the effect of removing label words from the effect of shortening the text.

Every document loses the same token count in the masked and sham arms. We check the count per document, not only in the mean. Masking can affect only documents that contain their own label terms. That is 86.3 percent of SHELF, 52.3 percent of Gutenberg, and 24.1 percent of L C S H Bench, so the test has less power on L C S H Bench than on SHELF.

The number of removed tokens also differs because the corpora carry different metadata. Masking removes an average of 9.13 tokens from SHELF, 1.89 from Gutenberg, and 0.63 from L C S H Bench. We therefore compare each masked score with its own sham rather than comparing masked scores across corpora.

The masking table reports subject classification macro F one averaged over the 21 distinct models measured in the masking arms, for each corpus in three conditions: unmasked, masked, and sham. On SHELF, masking lowers the score from 0.7978 to 0.7641, a drop of 0.0337, while the sham leaves it essentially unchanged at 0.7974. On Gutenberg, masking lowers 0.4318 to 0.4203, a drop of 0.0115, and on L C S H Bench it lowers 0.5248 to 0.5012, a drop of 0.0235. In both natural corpora the sham changes the score by less than 0.002. The sham column is the control: what a document loses by being shortened at all.

Removing label terms costs about 3.4 macro F one points on SHELF and 1.2 on Gutenberg, while the sham moves neither score materially. Retrieval behaves the same way, at minus 0.0396 masked against plus 0.0008 sham on SHELF. Label-term availability therefore contributes measurably to SHELF's absolute scores, more than it does in Gutenberg.

Masking changes the rankings only slightly. Correlation between masked and unmasked model order is 0.987 on SHELF, 0.988 on Gutenberg, and 0.983 on L C S H Bench. Removing random tokens changes none of the orders: the sham correlation is exactly 1.0. On SHELF, the difference between the masked and sham correlations is minus 0.013, with an interval from minus 0.063 to zero. The cross-corpus rankings also remain similar after masking. SHELF's agreement is 0.831 with Gutenberg and 0.748 with L C S H Bench, compared with 0.870 and 0.765 before masking.

Label-term availability raises scores but has little effect on model order.

Changes between generations. SHELF exists in two generations built with different prompts and gates. Their difference can be measured, but it cannot be assigned to one change in the pipeline.

The generation table reports how often label names appear in their own documents, by generation, with every document truncated to 200 words, for three label types. In the first generation, the subject class name appeared in 21.8 percent of documents, at least one topic string in 76.7 percent, and the genre form name in 7.3 percent. In the second generation, those rates fell to 13.4 percent for subject class, 45.0 percent for topics, and 1.4 percent for genre form.

Genre-form repetition fell by 81 percent and is now rare. Topic repetition fell less and remains common.

Topic leakage and mitigation. The cause is in the prompt. Genre and subject reach the writing model as descriptions, such as "spatial representations, geographic visualizations" rather than "Maps". Topics reach it as the exact strings. This difference accounts for the pattern in the generation table.

We tried describing topics too and rejected it before spending anything, because only 382 of 1,983 topic descriptions come from real scope notes. Another 1,546 are built from position in the subject tree and pick the wrong sense: "Information" resolves to a topic within criminal procedure, "Cloud computing" to distributed data processing, "Security" to investments. Writing from those would cut the leak by writing about the wrong subject.

What does work is an instruction. Telling the model to develop the subject without using the topic words as labels cuts the leak from 82.2 percent to 4.4 percent on one model, and from 61.5 percent to 23.1 percent on another.

Removing the topic words has a cost, though. We asked a blind judge, one that did not know which prompt had produced each document, whether the document still covered its assigned topics: 543 judgements across two generators. With the plain instruction, topic coverage fell by 11.7 points, with an interval from minus 19.5 to minus 3.4. When the instruction also supplied a trustworthy gloss of the topic, coverage fell by 6.5 points, with an interval from minus 13.7 to plus 1.2. The plain instruction therefore trades leakage for coverage. The gloss version may avoid that trade, but its interval includes zero, so we cannot say. The released generation keeps the original prompt.

We did not measure coverage by cosine similarity between the document and the topic string. That measure falls whenever the treatment removes the string itself, even if the document still covers the topic. A blind judgement of meaning does not depend on the words the treatment removes.

Weak and failed tasks. Several tasks and construction choices failed their intended checks. These failures define where the benchmark is informative and where it is not.

Weak clustering tasks. Adjusted Rand index is corrected for chance. Subject clustering separates the model panel, with a median of 0.3439 and a best score of 0.5152. Genre is much weaker, with a best score of 0.0921. Register peaks at 0.0678, and geographic clustering peaks at 0.0068. The geographic task does not support model comparison.

A geographic-label defect. In the first generation, 76.4 percent of documents carrying two geographic tags had tags from different regions. This was an artefact of independent sampling rather than a property of the text. The second generation samples compatible tags and checks the result against a shuffled-label control.

A rewrite increased label leakage. We tested a more discursive writing style as a way to reduce lexical prediction. It raised exact copying of label terms from 29.3 percent to 35.5 percent. T F I D F macro F one on a 20-subclass pilot task also rose from 0.639 to 0.724. We rejected the rewrite.

Suppressing topic words reduced coverage. A prompt instruction cut topic leakage, but blind judging found lower topic coverage. A gloss-based variant reduced that loss, although its interval included zero. The released generation keeps the original prompt because the study does not support a free improvement in both measures.

Thresholded pair scores were misleading. The first pair-task implementation chose a threshold on test labels and reported F one. For genre form, register, and audience, the median model then produced the all-positive result: an F one of 0.667 with accuracy of 0.500. The benchmark now uses A U C, which measures pair ordering without fitting a test-set threshold.

Run order affected the last decimal places. Unsorted embedding caches and variable thread counts caused score drift. The evaluator now sorts texts, fixes thread settings, and records run metadata. The measured drift is small relative to the reported effects, but older result files do not all carry the same provenance fields. The release preserves those files and names the result set used for each analysis.

## Section six. External validation.

Transfer of absolute scores. SHELF is designed to compare models on controlled bibliographic tasks. Its scores are not intended to predict accuracy on a library's records. We test that boundary with 21-class subject classification on Project Gutenberg passages and 4,924 English L C S H Bench records.

We fit T F I D F with logistic regression on each corpus and test it on all three. Macro F one is averaged across the 21 classes. This probe has no prior language training, so its transfer gap measures the corpora rather than model memory. It uses the full T F I D F matrix and a grouped 70 30 split on SHELF. The 0.8686 baseline in the classification table instead compresses T F I D F to 256 dimensions and uses the benchmark's stored sixty, twenty, twenty split, so the two in-domain scores are not expected to match.

The transfer table is a three-by-three matrix of subject classification macro F one. Rows are training corpora, columns are test corpora, and each cell carries an interval from resampling test documents. The diagonal holds the in-domain scores: SHELF trained and tested on itself reaches 0.8796, Gutenberg on itself reaches 0.5101, and L C S H Bench on itself reaches 0.5559. Every off-diagonal cell is far lower. Training on SHELF gives 0.3193 on Gutenberg and 0.4078 on L C S H Bench. Training on Gutenberg gives 0.2823 on SHELF and 0.2135 on L C S H Bench. Training on L C S H Bench gives 0.4458 on SHELF and 0.2800 on Gutenberg.

The diagonal measures how easy each corpus is within itself. SHELF reaches 0.8796 where Gutenberg reaches 0.5101 and LCSHBench 0.5559, so SHELF is a much easier classification problem than either natural corpus. That gap is consistent with the label-term excess measured in the benchmark diagnostics section.

Scores fall in every transfer direction. A probe trained on SHELF scores 0.8796 on SHELF but 0.3193 on Gutenberg, and a probe trained on Gutenberg scores 0.2823 on SHELF. Corpus size does not explain this: shrinking all three corpora to the same 3,016 documents leaves SHELF at 0.8052 on its own documents and 0.2341 on Gutenberg. Nor does document length, which differs sharply across the three corpora: with every document cut to its first 200 words, SHELF remains the easiest corpus to classify within itself, at 0.8521 against 0.4478 for Gutenberg and 0.5522 for LCSHBench.

Generated text is not the only cause. The two human-written corpora do not transfer to each other either: a probe trained on Gutenberg scores 0.2135 on LCSHBench, the lowest cell in the transfer table. Book passages and catalogue records differ in form and in cataloguing practice, and that difference matters even when people wrote both.

Read by column, SHELF is the better off-domain training source for both natural corpora. On LCSHBench records, a probe trained on SHELF scores 0.4078 where one trained on Gutenberg scores 0.2135; on Gutenberg passages, 0.3193 against 0.2800 from LCSHBench. SHELF and LCSHBench share Library of Congress vocabulary that literary prose does not. Part of the advantage is size: with SHELF cut to 3,016 documents, its score on Gutenberg falls to 0.2341. The conclusion is still narrow: a SHELF score describes performance on SHELF, not the accuracy to expect in production.

Transfer of model rankings. Benchmark scores need not transfer for model order to remain useful. We rank 24 distinct embedding models on the subject task in SHELF, Gutenberg, and L C S H Bench. Intervals bootstrap models, because the question is whether the order survives a different model panel.

The ranking table gives Spearman rank agreement, its 95 percent interval, and Kendall's tau for each pair of corpora, over 24 distinct embedding models, with intervals from 2,000 bootstrap resamples of the model set. SHELF against Gutenberg has a Spearman correlation of 0.870, with an interval from 0.61 to 0.98, and a Kendall correlation of 0.761. SHELF against L C S H Bench has a Spearman correlation of 0.765, with an interval from 0.43 to 0.96, and a Kendall correlation of 0.645. Gutenberg against L C S H Bench, the two natural corpora, has a Spearman correlation of 0.958, with an interval from 0.86 to 0.99, and a Kendall correlation of 0.841.

SHELF gives similar subject-model rankings to both natural corpora, and both intervals exclude zero. The agreement is lower than the 0.958 correlation between the natural corpora. The intervals overlap, so the table does not establish a difference between those correlations.

We then test whether the ranking agreement holds across four subject-task formulations. Classification agreement was already known at preregistration, on the smaller model panel available then: a Spearman correlation of 0.877 against Gutenberg and 0.777 against L C S H Bench. The panel has since grown, which is why the ranking table reports slightly different values for the same comparison. Before running retrieval, clustering, or pairs, we froze the decision rule for the resulting four-formulation claim. Agreement requires a Spearman correlation of at least 0.6 with a lower interval bound above zero, and at least three of four formulations must pass against both natural corpora. The dated record is distributed as a preregistration document in the evaluation repository.

The formulation table gives Spearman rank agreement by subject-task formulation against each natural corpus, with 95 percent model-bootstrap intervals; classification, retrieval, and clustering use 24 models and pairs use 25. Classification agrees at 0.870 with Gutenberg and 0.765 with L C S H Bench. Retrieval agrees at 0.813 and 0.898. Clustering agrees at 0.916 and 0.950. Pairs agree at 0.907 and 0.942. Every lower interval bound is well above zero: the lowest is 0.43, for classification against L C S H Bench, and the rest are 0.59 or higher.

All four formulations pass against both corpora. A preregistered stability check also supports the clustering row. Across five seeds, the median pairwise rank correlations are 0.991 on SHELF, 0.932 on Gutenberg, and 0.962 on L C S H Bench. One of the ten Gutenberg seed pairs is 0.892, below the 0.90 floor, but the preregistered rule applies the median, and all three corpora pass.

The capable-only sensitivity analysis removes both O G Bert models and RoBERTa without sentence-specific training. All eight comparisons still pass. Its weakest cell is subject classification against L C S H Bench at 0.655, with an interval from 0.22 to 0.93. The four formulations reuse labels, documents, and representations. They show that agreement is not confined to one formulation; they are not four independent validations.

## Section seven. Scope and limitations.

SHELF supports comparison among the evaluated models on its released tasks. Its controlled facets also support diagnosis: a model can be tested on subject, genre, audience, or register without relying on the correlations found in catalogue records. The following limits bound that use.

Reference points and external validity. Cataloguers have not annotated a SHELF sample, so the scores have no human agreement rate or expert ceiling. The benchmark shows how models differ on its labels, but not whether a remaining error would matter to a cataloguer. The zero-shot decoder comparison is a machine reference, not a substitute for human review.

That decoder comparison is also narrow. It covers subject classification only, uses four models, and gives the decoders no labelled example while the encoders are fitted on 37,795. It does not test genre form, where encoder scores are lowest. We therefore do not know whether prompted decoders would close that gap.

All SHELF documents are model-written, and neural retrievers can prefer model-written text. Using several writing models does not measure or remove that bias. A matched study of human and model-written text is still needed.

The external comparison covers subject labels only, because Gutenberg and L C S H Bench do not provide the other SHELF facets at comparable coverage. Agreement on subject classification, retrieval, clustering, and pairs does not validate the genre, audience, register, geography, or instruction tasks. The transfer matrix also uses one lexical probe. Its scores do not carry between the three corpora, but another classifier may lose a different amount.

Corpus and split provenance. The main results pool 42,532 original records with document-level splits and 20,367 later records with specification I Ds. The grouped-split guarantee therefore applies only to the later component. We cannot test whether versions of one original brief appear on both sides of a split. A complete core-only sweep under grouped splits would show how much this uncertainty affects the headline results.

The pooled corpus is also not balanced across writing models: its largest model supplies 47.7 percent of the documents. Comparisons among writing models must use the balanced factorial component. The released pair tasks come from the original corpus component, as stated in the pair table.

Models, tasks, and implementation. The evaluated encoders range from 22 million to 596 million parameters. This includes recent small and mid-size models, but not the billion-parameter systems at the top of general embedding leaderboards. A larger panel may produce a different order.

The evaluator omits the query and document prefixes recommended by individual model cards. One input format makes the comparison consistent, but it may favour models that need less prompting. These rankings apply to the unprompted protocol, not to each model's best configuration.

Several tasks do not separate the current models. Geographic clustering and the register and audience pair tasks remain at or near chance. They work as negative controls, but not as useful leaderboards.

Document length differs across models and corpora. Many encoders cut text at 512 tokens, while SHELF documents often exceed that limit. Running G T E ModernBERT at 2,048 and 8,192 tokens changed the mean across 32 task and corpus cells by minus 0.0006. Longer context did not help that model, but this experiment does not test the step from 512 tokens, or any other encoder.

Finally, the timing results come from one run and have no repeated-trial intervals. T F I D F uses C P U, encoders use G P U batches, local decoders process one document at a time, and the hosted model uses concurrent requests on undisclosed hardware. T F I D F reads whole documents while neural inputs have token limits. These are observed processing rates for one harness and machine, not hardware-neutral measures of latency, cost, or energy.

## Section eight. Conclusion.

SHELF tests bibliographic work that general leaderboards do not isolate. This release contains 62,899 documents and tasks for classification, clustering, retrieval, pair classification, and instruction retrieval. The results show why those tasks should remain separate. Current methods classify broad subjects well, yet struggle with fine genre forms, register, audience, and several clustering tasks. Sparse methods remain strong classifiers, while dense encoders lead retrieval. In the timing experiment, T F I D F has a near-best subject score and the highest measured processing rate.

The controlled data make these differences easier to diagnose. SHELF can vary subject, genre, audience, register, and writing model independently, and its factorial subset includes combinations unlikely to occur in most natural collections. But control does not make synthetic scores equivalent to production accuracy. Label terms make SHELF somewhat easier, some tasks remain near chance, and the corpus has no human catalogue judgement as a reference.

The comparisons with Project Gutenberg and L C S H Bench sharpen that boundary. Absolute scores change sharply across corpora, while subject-model rankings are more stable. SHELF can therefore help choose and compare methods on its released tasks, but it cannot predict accuracy on a library's catalogue. A future study with cataloguer annotations and a broader encoder panel would test both limits directly.

SHELF is a system as well as a fixed release. It can generate new documents after a future model's training cutoff while preserving the labels and task design. We release the corpus, source code, per-task results, and scripts under permissive licences on Hugging Face and on GitHub.

This concludes the recording of SHELF: A Synthetic Harness for Multi-Task Bibliographic Benchmarking.
