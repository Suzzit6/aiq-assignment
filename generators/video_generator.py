import os
import subprocess
from typing import Dict, Any, Optional

class VideoGenerator:
    """Handles Manim code generation and video rendering"""
    
    def __init__(self, config):
        self.config = config
        self.output_dir = "media/videos"
    
    def slide_json_to_manim(self, slide_json: Dict[str, Any], 
                           py_path: str = "lesson.py", 
                           class_name: str = "AutoLesson") -> str:
        """Convert slide JSON to Manim Python file"""
        
        if not slide_json or "slides" not in slide_json:
            raise ValueError("Invalid slide JSON structure")
        
        with open(py_path, "w", encoding="utf-8") as f:
            # Write imports and class definition
            f.write("from manim import *\n")
            f.write("import numpy as np\n\n")
            
            f.write(f"class {class_name}(Scene):\n")
            f.write("    def construct(self):\n")
            
            # Process each slide
            for i, slide in enumerate(slide_json["slides"]):
                f.write(f"\n        # Slide {slide['id']}: {slide['title']}\n")
                f.write("        self.clear()\n")
                
                # Create title
                title_text = slide['title'].replace('"', '\\"')
                f.write(f"        title = Text(r\"{title_text}\", font_size=36).to_edge(UP)\n")
                f.write("        self.play(FadeIn(title))\n")
                f.write("        self.wait(1)\n\n")
                
                # Process elements
                y_offset = 1.5
                for j, element in enumerate(slide.get("elements", [])):
                    if element["kind"] == "text":
                        text_content = element['text'].replace('"', '\\"')
                        f.write(f"        text_{j} = Text(r\"{text_content}\", font_size=24)\n")
                        f.write(f"        text_{j}.shift(DOWN * {y_offset})\n")
                        f.write(f"        self.play(FadeIn(text_{j}))\n")
                        f.write("        self.wait(1)\n")
                        y_offset += 0.8
                        
                    elif element["kind"] == "math":
                        latex_content = element['latex'].replace('"', '\\"')
                        f.write(f"        math_{j} = MathTex(r\"{latex_content}\", font_size=32)\n")
                        f.write(f"        math_{j}.shift(DOWN * {y_offset})\n")
                        f.write(f"        self.play(Write(math_{j}))\n")
                        f.write("        self.wait(1)\n")
                        y_offset += 1.0
                
                # Add visual hints if specified
                self._add_visual_hints(f, slide.get("visual_hint", ""))
                
                f.write("        self.wait(2)\n")
            
            # Final scene cleanup
            f.write("\n        # End scene\n")
            f.write("        self.wait(1)\n")
        
        return py_path
    
    def _add_visual_hints(self, file_handle, visual_hint: str):
        """Add visual elements based on hints"""
        hint_lower = visual_hint.lower()
        
        if "loss curve" in hint_lower or "gradient" in hint_lower:
            file_handle.write("\n        # Visual: Loss curve\n")
            file_handle.write("        axes = Axes(\n")
            file_handle.write("            x_range=[0, 10, 1],\n")
            file_handle.write("            y_range=[0, 5, 1],\n")
            file_handle.write("            x_length=6,\n")
            file_handle.write("            y_length=4\n")
            file_handle.write("        ).scale(0.6).to_edge(RIGHT)\n")
            file_handle.write("        curve = axes.plot(lambda x: 0.3*(x-5)**2 + 0.5, color=BLUE)\n")
            file_handle.write("        dot = Dot(color=RED).move_to(axes.c2p(0, 4))\n")
            file_handle.write("        self.play(Create(axes), Create(curve))\n")
            file_handle.write("        self.play(FadeIn(dot))\n")
            file_handle.write("        # Animate gradient descent\n")
            file_handle.write("        for x in np.linspace(0, 5, 10):\n")
            file_handle.write("            y = 0.3*(x-5)**2 + 0.5\n")
            file_handle.write("            self.play(dot.animate.move_to(axes.c2p(x, y)), run_time=0.3)\n")
            
        elif "network" in hint_lower or "neural" in hint_lower:
            file_handle.write("\n        # Visual: Neural Network\n")
            file_handle.write("        # Create simple network visualization\n")
            file_handle.write("        input_layer = VGroup(*[Circle(radius=0.2, color=BLUE) for _ in range(3)])\n")
            file_handle.write("        input_layer.arrange(DOWN, buff=0.5).shift(LEFT*3)\n")
            file_handle.write("        hidden_layer = VGroup(*[Circle(radius=0.2, color=GREEN) for _ in range(4)])\n")
            file_handle.write("        hidden_layer.arrange(DOWN, buff=0.3).shift(RIGHT*0)\n")
            file_handle.write("        output_layer = VGroup(*[Circle(radius=0.2, color=RED) for _ in range(2)])\n")
            file_handle.write("        output_layer.arrange(DOWN, buff=0.5).shift(RIGHT*3)\n")
            file_handle.write("        network = VGroup(input_layer, hidden_layer, output_layer).scale(0.5).to_edge(RIGHT)\n")
            file_handle.write("        self.play(FadeIn(network))\n")
    
    def render_video(self, py_path: str = "lesson.py", 
                    class_name: str = "AutoLesson", 
                    output_name: Optional[str] = None) -> bool:
        """Render the Manim video"""
        try:
            if not os.path.exists(py_path):
                raise FileNotFoundError(f"Manim file {py_path} not found")
            
            # Prepare command
            cmd = ["manim", self.config.video_quality, py_path, class_name]
            
            if output_name:
                cmd.extend(["-o", output_name])
            
            # Run manim command
            print(f"Rendering video with command: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("Video rendered successfully!")
                print(f"Output location: {self.output_dir}")
                return True
            else:
                print("Error rendering video:")
                print("STDOUT:", result.stdout)
                print("STDERR:", result.stderr)
                return False
                
        except FileNotFoundError as e:
            print(f"Manim not found. Please install manim: {e}")
            return False
        except Exception as e:
            print(f"Error during video rendering: {e}")
            return False
    
    def generate_video_from_json(self, slide_json: Dict[str, Any], 
                                concept_name: str = "lesson") -> bool:
        """Complete pipeline: JSON to video"""
        try:
            # Generate Python file
            py_filename = f"{concept_name.lower().replace(' ', '_')}.py"
            class_name = f"{concept_name.replace(' ', '')}Scene"
            
            py_path = self.slide_json_to_manim(
                slide_json, 
                py_path=py_filename, 
                class_name=class_name
            )
            
            # Render video
            success = self.render_video(
                py_path=py_path, 
                class_name=class_name,
                output_name=f"{concept_name.replace(' ', '_')}.mp4"
            )
            
            if success:
                print(f"Video generated successfully for concept: {concept_name}")
                print(f"Manim file: {py_path}")
            
            return success
            
        except Exception as e:
            print(f"Error in video generation pipeline: {e}")
            return False
    
    def clean_temp_files(self, py_path: str):
        """Clean up temporary Python files"""
        try:
            if os.path.exists(py_path):
                os.remove(py_path)
                print(f"Cleaned up temporary file: {py_path}")
        except Exception as e:
            print(f"Error cleaning up {py_path}: {e}")