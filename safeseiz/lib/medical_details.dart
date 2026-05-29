import 'package:flutter/material.dart';
import 'home.dart';
import 'home_dashboard.dart';

class MedicalDetailsPage extends StatelessWidget {
  const MedicalDetailsPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF3F4FA),
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: SingleChildScrollView(
                padding: const EdgeInsets.fromLTRB(18, 10, 18, 20),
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
                              size: 22,
                            ),
                            SizedBox(width: 2),
                            Icon(
                              Icons.signal_cellular_alt,
                              color: Color(0xFF474C5D),
                              size: 18,
                            ),
                          ],
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    const Text(
                      'Monday, Apr 14',
                      style: TextStyle(
                        color: Color(0xFFACB1C0),
                        fontSize: 12,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    const SizedBox(height: 4),
                    const Text(
                      'Medication',
                      style: TextStyle(
                        color: Color(0xFF3537C7),
                        fontSize: 40,
                        fontWeight: FontWeight.w800,
                        height: 1,
                      ),
                    ),
                    const SizedBox(height: 14),
                    _buildProgressCard(),
                    const Divider(height: 1, color: Color(0xFFE1E3EB)),
                    const SizedBox(height: 14),
                    _sectionHeader('MORNING - 8:00 AM'),
                    const SizedBox(height: 8),
                    const _MedicationTile(
                      name: 'Levetiracetam',
                      details: '500mg - Capsule',
                      statusText: 'Taken',
                      statusType: _MedicationStatus.taken,
                      isChecked: true,
                    ),
                    const _MedicationTile(
                      name: 'Valproate',
                      details: '200mg - Tablet',
                      statusText: 'Taken',
                      statusType: _MedicationStatus.taken,
                      isChecked: true,
                      showDivider: false,
                    ),
                    const SizedBox(height: 14),
                    _sectionHeader('AFTERNOON - 2:00 PM'),
                    const SizedBox(height: 8),
                    const _MedicationTile(
                      name: 'Levetiracetam',
                      details: '500mg - Capsule',
                      statusText: 'Taken',
                      statusType: _MedicationStatus.taken,
                      isChecked: true,
                    ),
                    const _MedicationTile(
                      name: 'Lamotrigine',
                      details: '100mg - Tablet',
                      statusText: 'Missed',
                      statusType: _MedicationStatus.missed,
                      isChecked: false,
                      ringColor: Color(0xFFE2AC2F),
                      showDivider: false,
                    ),
                    const SizedBox(height: 14),
                    _sectionHeader('EVENING - 9:00 PM'),
                    const SizedBox(height: 8),
                    const _MedicationTile(
                      name: 'Valproate',
                      details: '200mg - Tablet',
                      statusText: '9:00 PM',
                      statusType: _MedicationStatus.upcoming,
                      isChecked: false,
                      showDivider: false,
                    ),
                    const SizedBox(height: 16),
                    SizedBox(
                      width: double.infinity,
                      height: 52,
                      child: ElevatedButton(
                        onPressed: () {},
                        style: ElevatedButton.styleFrom(
                          backgroundColor: const Color(0xFF3537C7),
                          foregroundColor: Colors.white,
                          elevation: 0,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(16),
                          ),
                        ),
                        child: const Text(
                          '+ Add medication',
                          style: TextStyle(
                            fontSize: 16,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            _buildBottomNavigation(context),
          ],
        ),
      ),
    );
  }

  Widget _buildProgressCard() {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
      decoration: BoxDecoration(
        color: const Color(0xFFECECF8),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: const Color(0xFFDFE1F2)),
      ),
      child: Row(
        children: [
          const Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '3 of 5 taken today',
                  style: TextStyle(
                    color: Color(0xFF4A53B7),
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                    height: 1,
                  ),
                ),
                SizedBox(height: 10),
                _MedicationProgressBar(progress: 0.6),
              ],
            ),
          ),
          const SizedBox(width: 10),
          const Text(
            '60%',
            style: TextStyle(
              color: Color(0xFF3537C7),
              fontSize: 40,
              fontWeight: FontWeight.w800,
              height: 1,
            ),
          ),
        ],
      ),
    );
  }

  Widget _sectionHeader(String title) {
    return Text(
      title,
      style: const TextStyle(
        color: Color(0xFFA0A4B3),
        fontWeight: FontWeight.w800,
        fontSize: 12,
        letterSpacing: 0.7,
      ),
    );
  }

  Widget _buildBottomNavigation(BuildContext context) {
    return Container(
      padding: const EdgeInsets.fromLTRB(14, 8, 14, 14),
      decoration: const BoxDecoration(
        color: Colors.white,
        border: Border(top: BorderSide(color: Color(0xFFE5E6EF))),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          _BottomNavItem(
            icon: Icons.home_outlined,
            label: 'Home',
            isActive: false,
            onTap: () {
              Navigator.of(context).pushReplacement(
                MaterialPageRoute(
                  builder: (context) => const HomeDashboardPage(),
                ),
              );
            },
          ),
          _BottomNavItem(
            icon: Icons.assignment_outlined,
            label: 'Summary',
            isActive: false,
            onTap: () {
              Navigator.of(context).pushReplacement(
                MaterialPageRoute(builder: (context) => const HomePage()),
              );
            },
          ),
          _BottomNavItem(
            icon: Icons.medication_outlined,
            label: 'Medication',
            isActive: true,
            onTap: () {},
          ),
        ],
      ),
    );
  }
}

class _MedicationProgressBar extends StatelessWidget {
  const _MedicationProgressBar({required this.progress});

  final double progress;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 8,
      child: Stack(
        children: [
          Container(
            decoration: BoxDecoration(
              color: const Color(0xFFDADDF1),
              borderRadius: BorderRadius.circular(999),
            ),
          ),
          FractionallySizedBox(
            widthFactor: progress,
            child: Container(
              decoration: BoxDecoration(
                color: const Color(0xFF3537C7),
                borderRadius: BorderRadius.circular(999),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

enum _MedicationStatus { taken, missed, upcoming }

class _MedicationTile extends StatelessWidget {
  const _MedicationTile({
    required this.name,
    required this.details,
    required this.statusText,
    required this.statusType,
    required this.isChecked,
    this.ringColor = const Color(0xFFD1D5E2),
    this.showDivider = true,
  });

  final String name;
  final String details;
  final String statusText;
  final _MedicationStatus statusType;
  final bool isChecked;
  final Color ringColor;
  final bool showDivider;

  @override
  Widget build(BuildContext context) {
    Color chipBackground;
    Color chipForeground;

    switch (statusType) {
      case _MedicationStatus.taken:
        chipBackground = const Color(0xFFEBEDFD);
        chipForeground = const Color(0xFF4A53B7);
        break;
      case _MedicationStatus.missed:
        chipBackground = const Color(0xFFFCF4DE);
        chipForeground = const Color(0xFFC28C1C);
        break;
      case _MedicationStatus.upcoming:
        chipBackground = const Color(0xFFF1F2F6);
        chipForeground = const Color(0xFFB5BAC9);
        break;
    }

    return Container(
      padding: const EdgeInsets.symmetric(vertical: 11),
      decoration: BoxDecoration(
        border: showDivider
            ? const Border(bottom: BorderSide(color: Color(0xFFE8EAF2)))
            : null,
      ),
      child: Row(
        children: [
          Container(
            width: 30,
            height: 30,
            decoration: BoxDecoration(
              color: isChecked ? const Color(0xFF3537C7) : Colors.white,
              shape: BoxShape.circle,
              border: Border.all(
                color: isChecked ? const Color(0xFF3537C7) : ringColor,
                width: 2,
              ),
            ),
            child: isChecked
                ? const Icon(Icons.check, color: Colors.white, size: 16)
                : null,
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  style: const TextStyle(
                    color: Color(0xFF383D4C),
                    fontWeight: FontWeight.w700,
                    fontSize: 16,
                    height: 1,
                  ),
                ),
                const SizedBox(height: 3),
                Text(
                  details,
                  style: const TextStyle(
                    color: Color(0xFFA5AABC),
                    fontWeight: FontWeight.w600,
                    fontSize: 13,
                    height: 1,
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(width: 8),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 5),
            decoration: BoxDecoration(
              color: chipBackground,
              borderRadius: BorderRadius.circular(999),
            ),
            child: Text(
              statusText,
              style: TextStyle(
                color: chipForeground,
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

class _BottomNavItem extends StatelessWidget {
  const _BottomNavItem({
    required this.icon,
    required this.label,
    required this.isActive,
    required this.onTap,
  });

  final IconData icon;
  final String label;
  final bool isActive;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final color = isActive ? const Color(0xFF3537C7) : const Color(0xFFB6B8C3);

    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(10),
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, color: color, size: 22),
            const SizedBox(height: 2),
            Text(
              label,
              style: TextStyle(
                color: color,
                fontSize: 11,
                fontWeight: isActive ? FontWeight.w700 : FontWeight.w600,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
