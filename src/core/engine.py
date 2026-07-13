import queue
import numpy as np
import sounddevice as sd
from .config import SAMPLE_RATE, CHANNELS, BLOCKSIZE, DTYPE, QUEUE_SIZE

class AudioEngine:
    def __init__(self):
        self.queues: dict[int, queue.Queue] = {}
        self.master_volume = 1.0
        self.device_volumes: dict[int, float] = {}
        self.input_stream = None
        self.output_streams = []
        self.running = False
        self.peak_level = 0.0

    def input_callback(self, indata, frames, time, status):
        chunk = indata.copy()
        self.peak_level = float(np.max(np.abs(chunk)))
        for q in self.queues.values():
            try:
                q.put_nowait(chunk)
            except queue.Full:
                pass

    def make_output_callback(self, device_id):
        q = self.queues[device_id]
        silence = np.zeros((BLOCKSIZE, CHANNELS), dtype=DTYPE)
        for _ in range(4):
            q.put_nowait(silence.copy())

        def output_callback(outdata, frames, time, status):
            try:
                chunk = q.get_nowait()
                if chunk.shape[0] == frames:
                    vol = self.master_volume * self.device_volumes.get(device_id, 1.0)
                    outdata[:] = chunk * vol
                else:
                    outdata.fill(0)
            except queue.Empty:
                outdata.fill(0)
        return output_callback

    def start(self, capture_id, output_ids, device_volumes):
        self.device_volumes = device_volumes
        self.queues = {oid: queue.Queue(maxsize=QUEUE_SIZE) for oid in output_ids}

        self.input_stream = sd.InputStream(
            device=capture_id, channels=CHANNELS, samplerate=SAMPLE_RATE,
            blocksize=BLOCKSIZE, dtype=DTYPE, callback=self.input_callback,
        )
        self.output_streams = []
        for oid in output_ids:
            s = sd.OutputStream(
                device=oid, channels=CHANNELS, samplerate=SAMPLE_RATE,
                blocksize=BLOCKSIZE, dtype=DTYPE,
                callback=self.make_output_callback(oid),
            )
            self.output_streams.append(s)

        self.input_stream.start()
        for s in self.output_streams:
            s.start()
        self.running = True

    def stop(self):
        if self.input_stream:
            self.input_stream.stop()
            self.input_stream.close()
            self.input_stream = None
        for s in self.output_streams:
            s.stop()
            s.close()
        self.output_streams = []
        self.queues = {}
        self.running = False
        self.peak_level = 0.0
