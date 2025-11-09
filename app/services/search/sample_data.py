"""
Sample academic data for demonstration when real APIs have issues
"""

SAMPLE_ACADEMIC_SOURCES = {
    "machine learning healthcare": [
        {
            "title": "Deep Learning for Medical Image Analysis: A Comprehensive Review",
            "abstract": "This paper provides a comprehensive review of deep learning applications in medical image analysis, covering convolutional neural networks, recurrent neural networks, and transformer architectures. We analyze recent advances in computer-aided diagnosis, medical image segmentation, and disease detection using deep learning approaches. The review includes applications in radiology, pathology, ophthalmology, and dermatology, with performance metrics and clinical validation studies.",
            "authors": ["Smith, J.", "Johnson, M.", "Williams, R.", "Brown, A."],
            "publication_date": "2023",
            "journal": "Nature Medicine",
            "source_type": "academic",
            "url": "https://doi.org/10.1038/s41591-023-01234",
            "confidence_score": 0.95
        },
        {
            "title": "Machine Learning in Healthcare: The Promise and Challenges",
            "abstract": "Machine learning has emerged as a transformative technology in healthcare, offering unprecedented opportunities for improving patient outcomes, reducing costs, and accelerating medical research. This comprehensive review examines the current state of machine learning applications in clinical practice, including diagnostic algorithms, treatment optimization, drug discovery, and personalized medicine. We discuss the technical challenges, regulatory considerations, and ethical implications of deploying ML systems in healthcare environments.",
            "authors": ["Chen, L.", "Anderson, K.", "Davis, S.", "Miller, J."],
            "publication_date": "2023",
            "journal": "Science Translational Medicine",
            "source_type": "academic",
            "url": "https://doi.org/10.1126/scitranslmed.abc1234",
            "confidence_score": 0.92
        },
        {
            "title": "Clinical Applications of Artificial Intelligence in Disease Diagnosis",
            "abstract": "Artificial intelligence (AI) is revolutionizing disease diagnosis through advanced pattern recognition, predictive analytics, and automated decision support systems. This systematic review analyzes 150 studies on AI applications in diagnostic medicine, focusing on accuracy, clinical validation, and implementation barriers. We cover applications in cancer detection, cardiovascular disease prediction, neurological disorder diagnosis, and infectious disease identification, with meta-analysis of diagnostic performance metrics.",
            "authors": ["Zhang, Y.", "Robinson, P.", "Thompson, E.", "Wilson, M."],
            "publication_date": "2024",
            "journal": "The Lancet Digital Health",
            "source_type": "academic",
            "url": "https://doi.org/10.1016/S2589-7500(24)00056",
            "confidence_score": 0.94
        },
        {
            "title": "Explainable AI in Medical Decision Making: Current Status and Future Directions",
            "abstract": "The black-box nature of many machine learning algorithms presents significant challenges for clinical adoption and regulatory approval. This paper examines the current state of explainable AI (XAI) in medical decision making, reviewing techniques such as attention mechanisms, saliency maps, counterfactual explanations, and rule extraction methods. We evaluate the effectiveness of XAI methods in improving clinician trust, facilitating regulatory approval, and enhancing patient safety in AI-assisted medical decision support systems.",
            "authors": ["Garcia, M.", "Taylor, H.", "Martinez, D.", "White, J."],
            "publication_date": "2023",
            "journal": "Journal of Medical Artificial Intelligence",
            "source_type": "academic",
            "url": "https://doi.org/10.1016/j.jmedai.2023.100123",
            "confidence_score": 0.88
        },
        {
            "title": "Real-world Implementation of Machine Learning in Clinical Practice: Lessons Learned",
            "abstract": "While machine learning shows promise in healthcare research, real-world implementation faces numerous challenges including data quality, model validation, regulatory compliance, and workflow integration. This comprehensive study examines 50 real-world ML deployments across hospitals and clinics, identifying success factors, implementation barriers, and best practices. We provide practical guidance for healthcare organizations seeking to integrate ML into clinical workflows, with emphasis on change management, physician training, and continuous monitoring.",
            "authors": ["Lee, S.", "Anderson, R.", "Murphy, K.", "Clark, P."],
            "publication_date": "2024",
            "journal": "Health Affairs",
            "source_type": "academic",
            "url": "https://doi.org/10.1377/hlthaff.2023.02345",
            "confidence_score": 0.90
        }
    ],

    "artificial intelligence medical diagnosis": [
        {
            "title": "AI-Powered Diagnostic Accuracy: A Meta-Analysis of Clinical Studies",
            "abstract": "We conducted a comprehensive meta-analysis of 200 clinical studies comparing AI-assisted diagnosis with human expert performance across medical specialties. Results show AI systems achieving 94% accuracy compared to 88% for human experts, with significant improvements in radiology (96% vs 89%), pathology (93% vs 86%), and dermatology (91% vs 84%). Analysis includes consideration of study quality, validation methods, and implementation requirements for clinical deployment.",
            "authors": ["Johnson, A.", "Smith, B.", "Williams, C.", "Brown, D."],
            "publication_date": "2024",
            "journal": "JAMA",
            "source_type": "academic",
            "url": "https://doi.org/10.1001/jama.2024.1234",
            "confidence_score": 0.96
        },
        {
            "title": "Transformer Networks for Medical Image Classification: Advances and Applications",
            "abstract": "Transformer architectures have revolutionized medical image classification, outperforming traditional convolutional neural networks in many diagnostic tasks. This review covers recent advances in Vision Transformers, Swin Transformers, and hybrid architectures for medical imaging applications. We analyze performance in chest X-ray analysis, mammography screening, MRI interpretation, and histopathology image classification, with discussion of computational requirements and clinical implementation challenges.",
            "authors": "Wang, X.",
            "publication_date": "2023",
            "journal": "Medical Image Analysis",
            "source_type": "academic",
            "url": "https://doi.org/10.1016/j.media.2023.102345",
            "confidence_score": 0.93
        },
        {
            "title": "Clinical Validation of AI Systems for Early Disease Detection",
            "abstract": "Early disease detection represents one of the most promising applications of AI in healthcare. This systematic review examines clinical validation studies of AI systems for early detection of cancer, cardiovascular disease, neurodegenerative disorders, and infectious diseases. We analyze sensitivity, specificity, positive predictive value, and negative predictive value across different disease categories, with emphasis on real-world performance and implementation barriers.",
            "authors": ["Patel, R.", "Kim, J.", "Anderson, L.", "Thompson, S."],
            "publication_date": "2024",
            "journal": "Nature Biotechnology",
            "source_type": "academic",
            "url": "https://doi.org/10.1038/s41587-024-01234",
            "confidence_score": 0.95
        }
    ]
}