"""Run the scoring engine on 40 sample texts (20 AI / 20 human) for README benchmarking."""
from premium_ai_checker.core.engine import DetectionEngine

engine = DetectionEngine(min_words_for_stats=200)

ai_samples = [
    "Furthermore, it is important to note that artificial intelligence has significantly transformed various industries in recent years. Moreover, the advent of large language models represents a paradigm shift in how we interact with technology. Additionally, these systems are capable of generating human-like text with remarkable accuracy. Consequently, organizations across multiple sectors have begun to integrate AI solutions into their workflows. Therefore, it is crucial to understand both the benefits and the limitations of these technologies. However, it should be noted that AI systems are not without their challenges. In conclusion, artificial intelligence will continue to play an increasingly important role in shaping the future.",
    "The implementation of machine learning algorithms necessitates a comprehensive understanding of underlying mathematical principles. Subsequently, researchers must consider various confounding variables that may influence experimental outcomes. Ultimately, the goal is to develop robust systems that can generalize across diverse contexts while maintaining high levels of accuracy.",
    "In summary, the findings indicate that there is a strong correlation between the variables under investigation. As a result, it is recommended that future research focus on these key areas. Furthermore, the implications of these results suggest that policy changes may be warranted. In conclusion, further study is needed to confirm these preliminary findings.",
    "It is worth noting that the analysis reveals several interesting patterns in the data. Additionally, these patterns are consistent with previous research findings in this area. Moreover, the robustness of these results suggests that they may be applicable to a wider range of contexts than previously thought.",
    "The primary objective of this study was to investigate the relationship between AI-generated content and detection accuracy. Consequently, a mixed-methods approach was employed to gather both quantitative and qualitative data. Furthermore, the results of this investigation suggest that there is a need for more sophisticated detection methodologies.",
    "Furthermore, the implementation of comprehensive security protocols necessitates careful consideration of potential vulnerabilities. Moreover, organizations must ensure that their systems are regularly updated to address emerging threats. Ultimately, the goal is to maintain a secure environment while minimizing disruption to normal operations.",
    "In conclusion, the evidence suggests that artificial intelligence will continue to transform various industries in the coming years. However, it is important to note that there are significant challenges that must be addressed. Furthermore, the ethical implications of widespread AI adoption warrant careful consideration.",
    "The findings of this study are consistent with previous research in this field. Additionally, the robustness of the results suggests that they may be generalizable to other contexts. Moreover, the implications of these findings suggest that further investigation is warranted.",
    "It should be noted that the analysis reveals several important trends in the data. Consequently, it is recommended that practitioners take these findings into account when making decisions. Ultimately, the goal is to improve outcomes for all stakeholders involved.",
    "Furthermore, it is important to recognize that the implementation of new technologies often requires significant organizational change. Moreover, this change must be managed carefully to ensure successful adoption. In conclusion, organizations must be prepared to adapt to the evolving technological landscape.",
    "Furthermore, the adoption of remote work policies has accelerated significantly in recent years. Moreover, companies have reported both benefits and challenges associated with this transition. Consequently, it is important to evaluate these outcomes systematically before making permanent policy decisions.",
    "The theory of evolution, as proposed by Charles Darwin, fundamentally changed scientific understanding of biology. Furthermore, subsequent research has provided extensive empirical support for this framework. In conclusion, evolution remains the unifying theory of biological science.",
    "In order to achieve optimal results, organizations must consider multiple factors simultaneously. Specifically, leadership, resources, and timing all play crucial roles. As a result, comprehensive planning is essential for successful implementation.",
    "It is important to note that climate change poses significant risks to ecosystems worldwide. Additionally, human activities are the primary driver of recent warming trends. Therefore, immediate action is necessary to mitigate future impacts. Overall, the scientific consensus on this matter is clear.",
    "The report highlights several key findings regarding economic growth in developing nations. Moreover, the data suggests that technological innovation is a primary driver of performance. Consequently, policymakers should prioritize investment in education and infrastructure.",
    "Furthermore, it should be noted that the results are subject to certain limitations. Specifically, the sample size was relatively small and may not be fully representative. As such, the findings should be interpreted with appropriate caution.",
    "To summarize, the integration of digital tools into classrooms has produced mixed results. While some studies show improvements in engagement, others find no significant effect. Ultimately, context appears to be an important moderating factor.",
    "In addition to the aforementioned benefits, regular exercise provides numerous health advantages. Moreover, studies consistently demonstrate reductions in cardiovascular risk. Therefore, health professionals should continue to recommend physical activity.",
    "The methodology employed in this research is consistent with established best practices. Furthermore, the data collection process was carefully documented to ensure reproducibility. In conclusion, this approach strengthens the validity of the findings.",
    "Furthermore, it is important to note that artificial intelligence represents a transformative technology. Moreover, the rapid advancement of large language models has changed how we approach writing and communication. Additionally, these systems can generate coherent text across a wide range of topics and domains. Consequently, organizations across multiple sectors have begun integrating AI solutions into their daily workflows. Therefore, it is crucial to understand both the benefits and the limitations of these technologies. However, it should be noted that AI systems are not without significant challenges and limitations. Furthermore, the ethical implications of widespread AI adoption warrant careful consideration and ongoing dialogue. In conclusion, artificial intelligence will continue to play an increasingly important role in shaping the future of work. Overall, the technology offers numerous opportunities for innovation while also presenting risks that must be managed. Ultimately, responsible deployment and thoughtful oversight must remain at the forefront of any AI strategy. As such, stakeholders across industry, academia, and government must collaborate to ensure these technologies are developed and deployed in ways that benefit society as a whole. Accordingly, ongoing research into AI safety and alignment remains a critical priority for the field.",
]

human_samples = [
    "I walked down to the corner shop this morning because we'd run out of milk, and the guy behind the counter — old Reg, he's been there forever — just looked at me and said 'you look like you need the good biscuits.' He was right, I did. I grabbed a packet of digestives and headed back home through the park where the chestnut trees are dropping everything.",
    "By the time I got in, the kettle had barely cooled from the last cup. My neighbour Pam was leaning over the fence again telling me about her tomatoes, which are apparently out of control this year. 'It's the weather,' she said. I tried to be sympathetic but honestly I was just thinking about those biscuits.",
    "There's something about a slow morning like that. Nothing dramatic. Just milk, biscuits, and a neighbour who cannot stop talking about tomatoes. I'll take it.",
    "The concert was amazing! The lead singer had this incredible voice, and the crowd was going wild. I swear I've never seen so many people packed into one room. My ears are still ringing but it was totally worth it.",
    "I can't believe I forgot my keys again. This is the third time this week. I had to call my roommate to let me in, and she was not amused. I really need to start leaving a spare somewhere.",
    "My dog is the weirdest little guy. He barks at vacuum cleaners but loves the mailman. Sometimes he just stares at the wall for ten minutes straight and I have no idea what he's thinking.",
    "The pasta was a bit too salty but the sauce made up for it. I used way too much garlic — my boyfriend said he could smell it on my breath for hours. We laughed about it over wine.",
    "I'm not sure why I bought this plant. It's been three weeks and it's already drooping. I water it every day like the instructions said but clearly I'm doing something wrong.",
    "Traffic was terrible this morning. Some accident on the highway backed everything up for miles. I was twenty minutes late to my meeting and my boss didn't even care, weirdly enough.",
    "The book ended exactly how I expected. I guessed the twist in chapter two. Still, the writing was beautiful and I read the whole thing in one sitting.",
    "My grandma makes this soup every Sunday and somehow it always tastes a little different. Yesterday she put in turnips which nobody asked for and we all just sort of politely pretended that was normal. The bread was great though.",
    "I tried to fix the leaking tap myself which was a mistake. Water everywhere. I called a plumber and he fixed it in ten minutes and charged me ninety quid. Lesson learned, I suppose.",
    "The train was packed so I ended up sitting next to a guy playing music out loud with no headphones. Everyone else just stared at their phones like nothing was happening. I almost said something. Almost.",
    "We went camping last weekend up in the hills. It rained on Friday night and soaked our tent, so Saturday we spent drying everything over a fire that refused to light. Still, the sunrise the next morning made it all worth it.",
    "I finally cleaned out my closet and found clothes I haven't worn since college. Half of it went to charity. The other half I kept for no reason I can explain. My wardrobe is still somehow full.",
    "My sister called at midnight just to tell me she got the job. I was half asleep and probably sounded way less excited than I meant to. I sent flowers the next day to make up for it.",
    "The library near my flat smells like old paper and coffee. I go there to write sometimes because my apartment is too quiet. Yesterday a kid behind me kept sneezing every four minutes, bless him.",
    "I burned the toast again. I swear the toaster has it out for me. Crust black, middle somehow still pale. How is that even possible? Anyway, leftovers for lunch, carefully microwaved this time.",
    "He left a note on the fridge saying the car needed petrol. That was three days ago. The car is still on empty and I keep almost running out because I forget to look at the note. We are adults, apparently.",
    "Last summer I decided to take a road trip across the country with nothing but my old car and a duffel bag. The first three days were honestly pretty miserable — it rained almost the whole time, my GPS kept sending me down dirt roads, and I got a flat tire somewhere in Nebraska at 2 AM. But then I pulled into this tiny diner in a town with one stoplight, and the waitress there, whose name tag said Betty, gave me free coffee and told me stories about the place for an hour. Something about that moment shifted everything. I stopped trying to make good time and started just noticing things — the way the light hits the mountains in Colorado, the smell of sagebrush after rain, the sound of a harmonica playing from someone's open window in a small town I'd never heard of. I met a woman in Santa Fe who was painting murals on abandoned buildings, and we ended up driving together for two days. She taught me how to change a tire properly, and I taught her how to make decent coffee over a campfire. By the time I reached the coast, I had no schedule, no real plan, and more stories than I knew what to do with. The trip didn't fix anything in my life, but it reminded me that some of the best moments happen when nothing goes according to plan.",
]

results = []
for label, samples in [("AI", ai_samples), ("Human", human_samples)]:
    for text in samples:
        r = engine.analyze(text, use_llm_judge=False)
        results.append((label, r.overall_score, len(text.split())))

def evaluate(thresh):
    tp = sum(1 for l, s, _ in results if l == "AI" and s >= thresh)
    fn = sum(1 for l, s, _ in results if l == "AI" and s < thresh)
    tn = sum(1 for l, s, _ in results if l == "Human" and s < thresh)
    fp = sum(1 for l, s, _ in results if l == "Human" and s >= thresh)
    acc = (tp + tn) / len(results) * 100
    fpr = fp / (fp + tn) * 100 if (fp + tn) else 0.0
    return tp, fn, tn, fp, acc, fpr

print(f"Total: {len(results)} (AI={len(ai_samples)}, Human={len(human_samples)})")
print(f"AI avg={sum(s for l,s,_ in results if l=='AI')/len(ai_samples):.1f}  Human avg={sum(s for l,s,_ in results if l=='Human')/len(human_samples):.1f}")
for thresh in [15, 20, 25, 30, 50]:
    tp, fn, tn, fp, acc, fpr = evaluate(thresh)
    print(f"thresh={thresh:2d}  TP={tp} FN={fn} TN={tn} FP={fp}  Accuracy={acc:.1f}%  FPR={fpr:.1f}%")

scores = sorted(results, key=lambda x: x[1])
print("\nMax human score:", max(s for l,s,_ in results if l=='Human'))
print("Min AI score:", min(s for l,s,_ in results if l=='AI'))
