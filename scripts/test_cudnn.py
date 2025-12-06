"""Тест загрузки cuDNN библиотек."""
import os
import sys

# Добавляем путь к torch lib в PATH для загрузки DLL
torch_lib_path = os.path.join(os.path.dirname(__import__("torch").__file__), "lib")
if torch_lib_path not in os.environ.get("PATH", ""):
    os.environ["PATH"] = torch_lib_path + os.pathsep + os.environ.get("PATH", "")

try:
    import torch
    print(f"✅ PyTorch загружен: {torch.__version__}")
    print(f"✅ CUDA доступна: {torch.cuda.is_available()}")
    
    if torch.cuda.is_available():
        print(f"✅ cuDNN версия: {torch.backends.cudnn.version()}")
        print(f"✅ GPU: {torch.cuda.get_device_name(0)}")
        
        # Пробуем создать тензор на GPU
        test_tensor = torch.zeros(1).cuda()
        print("✅ Тест создания тензора на GPU: успешно")
        del test_tensor
        
        # Пробуем операцию, которая использует cuDNN
        x = torch.randn(1, 3, 224, 224).cuda()
        conv = torch.nn.Conv2d(3, 64, 3).cuda()
        y = conv(x)
        print("✅ Тест операции cuDNN (Conv2d): успешно")
        print("\n🎉 cuDNN работает корректно!")
    else:
        print("❌ CUDA недоступна")
        
except Exception as e:
    print(f"❌ Ошибка: {e}")
    import traceback
    traceback.print_exc()

