import torch
from laion_clap import CLAP_Module

class Recommender:
    def __init__(self):
        self.model = CLAP_Module(enable_fusion=False)
        self.model.load_ckpt()
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)

    def text_scores(self, prompts:list, audio_paths:list):
        with torch.no_grad():
            te = self.model.get_text_embedding(prompts)
            aa = self.model.get_audio_embedding_from_filelist(x=audio_paths)
            te = te/te.norm(dim=1, keepdim=True); aa = aa/aa.norm(dim=1, keepdim=True)
            return (te @ aa.T).cpu().numpy()
