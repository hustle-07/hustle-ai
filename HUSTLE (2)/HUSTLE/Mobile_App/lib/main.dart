import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:math' as math;
import 'package:speech_to_text/speech_to_text.dart' as stt;
import 'package:animate_do/animate_do.dart';
import 'package:google_fonts/google_fonts.dart';

void main() {
  runApp(const MaterialApp(
    debugShowCheckedModeBanner: false,
    home: StonicDashboard(),
  ));
}

class StonicDashboard extends StatefulWidget {
  const StonicDashboard({super.key});

  @override
  _StonicDashboardState createState() => _StonicDashboardState();
}

class _StonicDashboardState extends State<StonicDashboard> with SingleTickerProviderStateMixin {
  late stt.SpeechToText _speech;
  bool _isListening = false;
  String _status = "SYSTEM STANDBY";
  late AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _speech = stt.SpeechToText();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 4),
    )..repeat();
  }

  void _listen() async {
    if (!_isListening) {
      bool available = await _speech.initialize();
      if (available) {
        setState(() => _isListening = true);
        setState(() => _status = "LISTENING...");
        _speech.listen(onResult: (val) {
          if (val.finalResult) {
            _sendCommand(val.recognizedWords);
          }
        });
      }
    } else {
      setState(() => _isListening = false);
      _speech.stop();
    }
  }

  Future<void> _sendCommand(String query) async {
    setState(() => _status = "PROCESSING...");
    try {
      // REPLACE WITH YOUR PC IP
      final response = await http.post(
        Uri.parse('http://192.168.1.10:5000/api/chat'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'message': query}),
      );
      if (response.statusCode == 200) {
        setState(() => _status = "SUCCESS");
      }
    } catch (e) {
      setState(() => _status = "CONNECTION ERROR");
    }
    Future.delayed(const Duration(seconds: 2), () {
      setState(() => _status = "SYSTEM STANDBY");
      setState(() => _isListening = false);
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF010114), // Deep Stonic Blue
      body: Stack(
        children: [
          // Hexagonal Pattern Overlay (Simulated)
          Opacity(
            opacity: 0.1,
            child: GridPaper(
              color: Colors.cyanAccent.withOpacity(0.5),
              divisions: 1,
              subdivisions: 1,
              interval: 100,
            ),
          ),
          
          Column(
            children: [
              const SizedBox(height: 60),
              FadeInDown(
                child: Text(
                  "STONIC AI | HUSTLE BRIDGE",
                  style: GoogleFonts.orbitron(
                    color: Colors.cyanAccent,
                    fontSize: 12,
                    letterSpacing: 4,
                  ),
                ),
              ),
              const Spacer(),
              
              // Animated Pulse Core
              Center(
                child: AnimatedBuilder(
                  animation: _controller,
                  builder: (context, child) {
                    return Stack(
                      alignment: Alignment.center,
                      children: [
                        // Outer Pulsing Glow
                        Container(
                          width: 280 + (20 * math.sin(_controller.value * 2 * math.pi)),
                          height: 280 + (20 * math.sin(_controller.value * 2 * math.pi)),
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            boxShadow: [
                              BoxShadow(
                                color: _isListening ? Colors.pinkAccent.withOpacity(0.3) : Colors.cyanAccent.withOpacity(0.2),
                                blurRadius: 40,
                                spreadRadius: 10,
                              )
                            ],
                          ),
                        ),
                        // Rotating RINGS
                        Transform.rotate(
                          angle: _controller.value * 2 * math.pi,
                          child: CustomPaint(
                            size: const Size(250, 250),
                            painter: CorePainter(_isListening),
                          ),
                        ),
                        // Center Button
                        GestureDetector(
                          onTap: _listen,
                          child: Container(
                            width: 120,
                            height: 120,
                            decoration: BoxDecoration(
                              shape: BoxShape.circle,
                              gradient: RadialGradient(
                                colors: [
                                  _isListening ? Colors.pink : Colors.cyan,
                                  Colors.black,
                                ],
                              ),
                              border: Border.all(color: Colors.white24),
                            ),
                            child: Icon(
                              _isListening ? Icons.graphic_eq : Icons.mic_none,
                              color: Colors.white,
                              size: 40,
                            ),
                          ),
                        ),
                      ],
                    );
                  },
                ),
              ),
              
              const Spacer(),
              
              // Status Panel
              Container(
                padding: const EdgeInsets.symmetric(vertical: 40),
                child: Column(
                  children: [
                    Text(
                      _status,
                      style: GoogleFonts.shareTechMono(
                        color: _status.contains("ERROR") ? Colors.redAccent : Colors.cyanAccent,
                        fontSize: 24,
                        letterSpacing: 8,
                      ),
                    ),
                    const SizedBox(height: 10),
                    Container(
                      width: 200,
                      height: 1,
                      color: Colors.cyanAccent.withOpacity(0.3),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class CorePainter extends CustomPainter {
  final bool isListening;
  CorePainter(this.isListening);

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final paint = Paint()
      ..color = isListening ? Colors.pinkAccent : Colors.cyanAccent
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.0;

    // Draw multiple segmented rings
    for (var i = 0; i < 3; i++) {
      double radius = 100.0 - (i * 20);
      canvas.drawArc(
        Rect.fromCircle(center: center, radius: radius),
        0,
        1,
        false,
        paint,
      );
      canvas.drawArc(
        Rect.fromCircle(center: center, radius: radius),
        2,
        1,
        false,
        paint,
      );
      canvas.drawArc(
        Rect.fromCircle(center: center, radius: radius),
        4,
        1,
        false,
        paint,
      );
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => true;
}
