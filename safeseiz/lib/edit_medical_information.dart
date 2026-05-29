import 'package:flutter/material.dart';

class EditMedicalInformationPage extends StatelessWidget {
  const EditMedicalInformationPage({super.key});

  @override
  Widget build(BuildContext context) {
    const brandBlue = Color(0xFF3537C7);

    return Scaffold(
      backgroundColor: const Color(0xFFF3F4FA),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(18, 10, 18, 16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  const Text(
                    '9:41',
                    style: TextStyle(
                      color: Color(0xFF3A3E4D),
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  Row(
                    children: const [
                      Icon(
                        Icons.more_horiz,
                        color: Color(0xFF474C5D),
                        size: 20,
                      ),
                      SizedBox(width: 2),
                      Icon(
                        Icons.signal_cellular_alt,
                        color: Color(0xFF474C5D),
                        size: 16,
                      ),
                    ],
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  InkWell(
                    onTap: () => Navigator.of(context).pop(),
                    borderRadius: BorderRadius.circular(20),
                    child: Container(
                      width: 34,
                      height: 34,
                      decoration: const BoxDecoration(
                        color: Color(0xFFE7E9F4),
                        shape: BoxShape.circle,
                      ),
                      child: const Icon(
                        Icons.arrow_back_ios_new_rounded,
                        size: 14,
                        color: Color(0xFF5B61AE),
                      ),
                    ),
                  ),
                  const SizedBox(width: 10),
                  const Text(
                    'Medical information',
                    style: TextStyle(
                      color: brandBlue,
                      fontSize: 22,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              const Divider(height: 1, color: Color(0xFFE1E3EB)),
              const SizedBox(height: 14),
              _sectionTitle('Diagnosis'),
              const SizedBox(height: 8),
              _sectionCard(
                children: const [
                  _DataRow(
                    label: 'Date diagnosed',
                    value: 'Mar 2019',
                    showDivider: true,
                  ),
                  _DataRow(
                    label: 'Frequency',
                    value: '2× per month',
                    showDivider: true,
                  ),
                  _DataRow(
                    label: 'Last seizure',
                    value: '3 days ago',
                    showDivider: false,
                  ),
                ],
              ),
              const SizedBox(height: 14),
              _sectionTitle('Seizure Types'),
              const SizedBox(height: 8),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 12,
                ),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(color: const Color(0xFFE4E6F0)),
                ),
                child: const Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    _TypeTag(label: 'Focal'),
                    _TypeTag(label: 'Tonic-clonic'),
                  ],
                ),
              ),
              const SizedBox(height: 14),
              _sectionTitle('Medications'),
              const SizedBox(height: 8),
              _sectionCard(
                children: const [
                  _MedicationRow(
                    name: 'Levetiracetam',
                    details: '500mg · Next dose 11:00 AM',
                    showDivider: true,
                  ),
                  _MedicationRow(
                    name: 'Valproate',
                    details: '200mg · Next dose 9:00 PM',
                    showDivider: false,
                  ),
                ],
              ),
              const SizedBox(height: 14),
              _sectionTitle("Doctor's Notes"),
              const SizedBox(height: 8),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.fromLTRB(14, 12, 12, 12),
                decoration: BoxDecoration(
                  color: const Color(0xFFEDEFF8),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Row(
                  children: const [
                    SizedBox(
                      width: 4,
                      height: 54,
                      child: ColoredBox(color: brandBlue),
                    ),
                    SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        'Avoid sleep deprivation. Follow up in\n3 months. Monitor for aura patterns.',
                        style: TextStyle(
                          color: Color(0xFF6E7485),
                          fontSize: 13,
                          fontWeight: FontWeight.w600,
                          height: 1.35,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 18),
              SizedBox(
                width: double.infinity,
                height: 48,
                child: ElevatedButton(
                  onPressed: () {},
                  style: ElevatedButton.styleFrom(
                    backgroundColor: brandBlue,
                    foregroundColor: Colors.white,
                    elevation: 0,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(14),
                    ),
                  ),
                  child: const Text(
                    'Edit medical information',
                    style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _sectionCard({required List<Widget> children}) {
    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: const Color(0xFFE4E6F0)),
      ),
      child: Column(children: children),
    );
  }

  Widget _sectionTitle(String title) {
    return Text(
      title.toUpperCase(),
      style: const TextStyle(
        color: Color(0xFFA6ABBA),
        fontWeight: FontWeight.w800,
        fontSize: 13,
        letterSpacing: 0.9,
      ),
    );
  }
}

class _DataRow extends StatelessWidget {
  const _DataRow({
    required this.label,
    required this.value,
    required this.showDivider,
  });

  final String label;
  final String value;
  final bool showDivider;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
      decoration: BoxDecoration(
        border: showDivider
            ? const Border(bottom: BorderSide(color: Color(0xFFE9EBF3)))
            : null,
      ),
      child: Row(
        children: [
          Expanded(
            child: Text(
              label,
              style: const TextStyle(
                color: Color(0xFF9CA1B1),
                fontWeight: FontWeight.w600,
                fontSize: 15,
              ),
            ),
          ),
          Text(
            value,
            style: const TextStyle(
              color: Color(0xFF4B53B3),
              fontWeight: FontWeight.w700,
              fontSize: 16,
            ),
          ),
        ],
      ),
    );
  }
}

class _TypeTag extends StatelessWidget {
  const _TypeTag({required this.label});

  final String label;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
      decoration: BoxDecoration(
        color: const Color(0xFF3537C7),
        borderRadius: BorderRadius.circular(999),
      ),
      child: Text(
        label,
        style: const TextStyle(
          color: Colors.white,
          fontWeight: FontWeight.w700,
          fontSize: 14,
        ),
      ),
    );
  }
}

class _MedicationRow extends StatelessWidget {
  const _MedicationRow({
    required this.name,
    required this.details,
    required this.showDivider,
  });

  final String name;
  final String details;
  final bool showDivider;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 11),
      decoration: BoxDecoration(
        border: showDivider
            ? const Border(bottom: BorderSide(color: Color(0xFFE9EBF3)))
            : null,
      ),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  style: const TextStyle(
                    color: Color(0xFF2D3241),
                    fontWeight: FontWeight.w700,
                    fontSize: 16,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  details,
                  style: const TextStyle(
                    color: Color(0xFFA1A6B6),
                    fontWeight: FontWeight.w600,
                    fontSize: 13,
                  ),
                ),
              ],
            ),
          ),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
            decoration: BoxDecoration(
              color: const Color(0xFFE6F6EF),
              borderRadius: BorderRadius.circular(999),
            ),
            child: const Text(
              'Active',
              style: TextStyle(
                color: Color(0xFF3CA66D),
                fontWeight: FontWeight.w700,
                fontSize: 13,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
